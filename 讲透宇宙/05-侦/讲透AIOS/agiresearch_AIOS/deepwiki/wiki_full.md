# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/assets/aios-figs/details.png](docs/assets/aios-figs/details.png)
- [docs/assets/aios-figs/stage1.png](docs/assets/aios-figs/stage1.png)
- [docs/assets/aios-figs/stage2.5.png](docs/assets/aios-figs/stage2.5.png)
- [docs/assets/aios-figs/stage2.png](docs/assets/aios-figs/stage2.png)
- [docs/assets/aios-figs/stage3.png](docs/assets/aios-figs/stage3.png)
- [docs/assets/aios-figs/stage4.png](docs/assets/aios-figs/stage4.png)
- [requirements.txt](requirements.txt)

</details>



AIOS (AI Agent Operating System) is an operating system for LLM-based AI agents. It provides a kernel-level abstraction layer that manages computational resources (LLMs, memory, storage, tools) required by agents, enabling multiple agents to run concurrently with proper resource scheduling and isolation.

**Purpose and Scope**: This page provides a high-level introduction to AIOS architecture, core concepts, and deployment patterns. For detailed information about specific subsystems, see:
- Architecture details: [Architecture Overview](#1.1)
- Component details: [Key Components](#1.2)
- Installation guide: [Getting Started](#1.3)
- Kernel internals: [AIOS Kernel](#2)
- Resource management: [Resource Management](#3)
- Configuration details: [Configuration and Deployment](#4)

## What is AIOS?

AIOS addresses fundamental challenges in developing and deploying LLM-based agents:

- **Resource Management**: Manages access to LLMs, memory, storage, and external tools as shared system resources.
- **Concurrent Execution**: Allows multiple agents to run simultaneously with proper scheduling and context switching.
- **Abstraction Layer**: Provides a unified interface to heterogeneous LLM backends (OpenAI, Gemini, Anthropic, Groq, HuggingFace, Ollama, vLLM, etc.) [aios/llm_core/adapter.py:18-30]().
- **Agent Lifecycle**: Handles agent submission, execution tracking, and result retrieval via the `AgentFactory` [runtime/launch.py:251-259]().

AIOS embeds large language models into an operating system paradigm, treating agents as processes that make system calls to access resources.

**Sources**: [README.md:1-23](), [README.md:61-128]()

## Two-Layer Architecture

### AIOS Kernel and AIOS SDK

AIOS consists of two primary components that work together:

**Code-to-Entity Mapping: AIOS System Structure**
```mermaid
graph TB
    subgraph "User/Developer Layer"
        User["Agent Users"]
        Dev["Agent Developers"]
    end
    
    subgraph "AIOS SDK - Cerebrum Repository"
        SDK["Cerebrum SDK<br/>github.com/agiresearch/Cerebrum"]
        AgentFrameworks["Agent Frameworks<br/>OpenAGI, AutoGen, MetaGPT"]
        QueryAPIs["Query APIs<br/>LLMQuery, MemoryQuery, StorageQuery, ToolQuery"]
    end
    
    subgraph "AIOS Kernel - runtime/launch.py"
        FastAPI["FastAPI Server<br/>app = FastAPI()<br/>localhost:8000"]
        Syscall["SyscallExecutor<br/>aios/syscall/syscall.py"]
        Queues["Global Request Queues<br/>global_llm_req_queue<br/>global_memory_req_queue"]
        Scheduler["Scheduler<br/>FIFOScheduler or RRScheduler<br/>aios/scheduler/"]
        
        subgraph "Resource Managers"
            LLM["LLMAdapter<br/>aios/llm_core/adapter.py"]
            Mem["MemoryManager<br/>aios/memory/manager.py"]
            Stor["StorageManager<br/>aios/storage/storage.py"]
            Tool["ToolManager<br/>aios/tool/manager.py"]
        end
    end
    
    subgraph "External Resources"
        LLMBackends["LLM Backends<br/>HfLocalBackend, VLLMLocalBackend<br/>OllamaBackend, LiteLLM"]
        VectorDB["Vector Databases<br/>ChromaRetriever, QdrantRetriever"]
        Redis["Redis<br/>File Versioning"]
        MCPServer["MCP Server<br/>Computer-Use Tools"]
    end
    
    User --> SDK
    Dev --> SDK
    SDK --> QueryAPIs
    QueryAPIs -->|HTTP POST /query| FastAPI
    
    FastAPI --> Syscall
    Syscall --> Queues
    Queues --> Scheduler
    
    Scheduler --> LLM
    Scheduler --> Mem
    Scheduler --> Stor
    Scheduler --> Tool
    
    LLM --> LLMBackends
    Mem --> VectorDB
    Stor --> VectorDB
    Stor --> Redis
    Tool --> MCPServer
```

**AIOS Kernel** (this repository) acts as the operating system kernel:
- Runs as a FastAPI server via `uvicorn runtime.launch:app` on port 8000 [runtime/launch.py:1-50]().
- Manages system resources: LLMs, memory, storage, tools.
- Handles request scheduling and concurrent execution.
- Provides HTTP API endpoints for agent interaction [runtime/launch.py:660-692]().

**AIOS SDK (Cerebrum)** enables agent development:
- Located at [github.com/agiresearch/Cerebrum](https://github.com/agiresearch/Cerebrum).
- Provides `LLMQuery`, `MemoryQuery`, `StorageQuery`, `ToolQuery` interfaces [README.md:25-30]().
- Integrates with existing agent frameworks (OpenAGI, AutoGen, MetaGPT, Open Interpreter).
- Must be installed on any machine running agents [requirements.txt:14]().

**Sources**: [README.md:14-30](), [runtime/launch.py:1-50](), [aios/syscall/syscall.py:31-43]()

## Core Concepts

### System Call Mechanism

AIOS implements a syscall-based architecture. Agents interact with kernel resources through typed syscall objects defined in `aios/syscall/syscall.py`:

**Code-to-Entity Mapping: Syscall Lifecycle**
```mermaid
graph LR
    Agent["Agent Application"]
    Query["Query Object<br/>LLMQuery, MemoryQuery"]
    Syscall["Syscall Object<br/>LLMSyscall, MemorySyscall<br/>StorageSyscall, ToolSyscall"]
    Queue["Global Queue<br/>global_llm_req_queue<br/>global_memory_req_queue"]
    Scheduler["Scheduler Thread<br/>aios/scheduler/base_scheduler.py"]
    Manager["Resource Manager<br/>address_request()"]
    
    Agent -->|"SDK Call"| Query
    Query -->|"POST /query"| Syscall
    Syscall -->|"Enqueue<br/>syscall.start()"| Queue
    Queue -->|"Dequeue"| Scheduler
    Scheduler -->|"Execute"| Manager
    Manager -->|"Set response<br/>syscall.set_response()"| Syscall
    Syscall -->|"syscall.join()<br/>Return result"| Agent
```

The `SyscallExecutor` class in [aios/syscall/syscall.py:31-305]() orchestrates this flow:
1. **Syscall Creation**: `create_syscall()` converts query objects to typed syscall objects.
2. **Queueing**: Syscalls are added to global queues via `global_*_req_queue_add_message()`.
3. **Blocking Wait**: `syscall.start()` and `syscall.join()` block until the scheduler processes the request.
4. **Response**: Scheduler sets response via `syscall.set_response()` and triggers `syscall.event.set()`.

**Sources**: [aios/syscall/syscall.py:31-305](), [README.md:25-30]()

### Resource Management as System Resources

AIOS manages four primary resource types via specialized managers:

| Resource | Manager Class | Configuration | Backends |
|----------|---------------|---------------|----------|
| **LLM** | `LLMAdapter` | `config.yaml:llms` | OpenAI, Gemini, Anthropic, Groq, HfLocal, Ollama, vLLM [aios/llm_core/adapter.py:18-30]() |
| **Memory** | `MemoryManager` | `config.yaml:memory` | ChromaDB, QdrantDB (vector storage) [aios/memory/retrievers.py:1-20]() |
| **Storage** | `StorageManager` | `config.yaml:storage` | LSFS (Logical Semantic File System), Redis [README.md:47-48]() |
| **Tool** | `ToolManager` | `config.yaml:tool` | MCP Server, LiteCUA (Computer-Use) [README.md:31-38]() |

**Sources**: [README.md:14-23](), [aios/config/config.yaml:1-101]()

### Scheduling Strategies

AIOS provides two scheduler implementations:

- **FIFO Scheduler** ([aios/scheduler/fifo_scheduler.py:33-347]()): Processes requests in first-in-first-out order. Batches LLM requests with configurable `batch_interval` (default 1.0s).
- **Round Robin Scheduler** ([aios/scheduler/rr_scheduler.py:32-295]()): Time-slices requests with configurable `time_slice` (default 1.0s). Supports context saving/restoration via `SimpleContextManager`.

**Sources**: [aios/scheduler/fifo_scheduler.py:33-347](), [aios/scheduler/rr_scheduler.py:32-295](), [runtime/launch.py:217-259]()

## Component Initialization Flow

The kernel initialization sequence is orchestrated by [runtime/launch.py:277-328]():

```mermaid
graph TD
    Start["System Startup<br/>uvicorn runtime.launch:app"]
    LoadConfig["ConfigManager.refresh()<br/>Load config.yaml and .env"]
    
    InitLLM["initialize_llm_cores()<br/>Create LLMAdapter"]
    InitStorage["initialize_storage_manager()<br/>Create StorageManager"]
    InitMemory["initialize_memory_manager()<br/>Create MemoryManager"]
    InitTool["initialize_tool_manager()<br/>Create ToolManager"]
    InitScheduler["initialize_scheduler()<br/>Create FIFO or RR Scheduler"]
    InitFactory["initialize_agent_factory()<br/>Create ThreadPoolExecutor"]
    
    Components["active_components dict<br/>llms, storage, memory,<br/>tool, scheduler, factory"]
    Ready["Server Ready<br/>localhost:8000"]
    
    Start --> LoadConfig
    LoadConfig --> InitLLM
    InitLLM --> InitStorage
    InitStorage --> InitMemory
    InitMemory --> InitTool
    InitTool --> InitScheduler
    InitScheduler --> InitFactory
    InitFactory --> Components
    Components --> Ready
```

The `/core/refresh` endpoint ([runtime/launch.py:403-421]()) can reload configuration and reinitialize all components without restarting the server.

**Sources**: [runtime/launch.py:277-328](), [runtime/launch.py:147-275](), [runtime/launch.py:403-421]()

## Deployment Modes

AIOS supports multiple deployment configurations:

- **Mode 1 - Local Kernel** ([README.md:70-79]()): AIOS kernel and agents run on the same machine. Simplest for development.
- **Mode 2 - Remote Kernel** ([README.md:80-89]()): AIOS kernel runs on a powerful server (ARM); agents run on resource-restricted clients (AUM/ADM). Communication via HTTP API.

**Sources**: [README.md:61-128](), [README.md:204-206]()

## Installation and Configuration

### Installation

AIOS requires Python 3.10 or 3.11. 

**Install AIOS Kernel:**
```bash
git clone https://github.com/agiresearch/AIOS.git
python3.10 -m venv venv && source venv/bin/activate
uv pip install -r requirements.txt
```

**Install AIOS SDK (Cerebrum):**
```bash
git clone https://github.com/agiresearch/Cerebrum.git
cd Cerebrum && uv pip install -e .
```

**Launch the kernel:**
```bash
bash runtime/launch_kernel.sh
```

**Sources**: [README.md:136-337](), [requirements.txt:1-26]()

### Configuration Files

AIOS uses `config.yaml` ([aios/config/config.yaml:1-101]()) and `.env` ([.env.example:1-6]()) for API keys. The `ConfigManager` singleton loads these sources. The `_setup_api_keys()` method in `LLMAdapter` checks `config.yaml` first, then falls back to environment variables [aios/llm_core/adapter.py:134-168]().

**Sources**: [aios/config/config.yaml:1-101](), [README.md:210-237](), [aios/llm_core/adapter.py:134-168]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/assets/aios-figs/architecture.jpg](docs/assets/aios-figs/architecture.jpg)
- [docs/assets/aios-figs/architecture.png](docs/assets/aios-figs/architecture.png)
- [docs/assets/aios-figs/scheduler.jpg](docs/assets/aios-figs/scheduler.jpg)
- [docs/assets/aios-figs/scheduler.png](docs/assets/aios-figs/scheduler.png)
- [requirements.txt](requirements.txt)
- [runtime/launch.py](runtime/launch.py)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)

</details>



## Purpose and Scope

This page provides a detailed explanation of AIOS's two-layer architecture, examining how the AIOS Kernel and AIOS SDK work together to provide an operating system for LLM agents. It covers the kernel's internal component topology, the request processing pipeline, and initialization flow.

For information about:
- Individual component details (LLM, Memory, Storage, Tool managers), see [Key Components](#1.2)
- Quick setup instructions, see [Getting Started](#1.3)
- Kernel implementation details, see [AIOS Kernel](#2)
- Configuration and deployment options, see [Configuration and Deployment](#4)

**Sources:** [README.md:14-29](), [README.md:61-128]()

---

## Two-Layer Architecture

AIOS is structured as a two-layer system that separates kernel-level resource management from agent-level development interfaces.

### Layer 1: AIOS Kernel

The **AIOS Kernel** (this repository) acts as an abstraction layer over the operating system, managing resources that agents require. It provides:

- **Resource Management**: Coordinates access to LLMs, memory, storage, and tools [README.md:20-23]().
- **Scheduling**: Manages concurrent agent execution using FIFO or Round Robin schedulers [runtime/launch.py:19-20]().
- **System Call Interface**: Provides a unified API for agent resource requests [aios/syscall/syscall.py:22]().
- **FastAPI Server**: Exposes HTTP endpoints for remote and local agent interaction [runtime/launch.py:43-45]().

The kernel is implemented as a FastAPI application launched via `uvicorn runtime.launch:app` and runs on port 8000 by default [runtime/launch.py:43]().

### Layer 2: AIOS SDK (Cerebrum)

The **AIOS SDK** (separate [Cerebrum](https://github.com/agiresearch/Cerebrum) repository) enables agent developers to build and run agent applications. It provides:

- **Agent Development APIs**: High-level interfaces for creating agents.
- **Communication Layer**: Handles interaction with the AIOS Kernel via HTTP or local calls.
- **Query Abstractions**: Type-safe query objects (`LLMQuery`, `MemoryQuery`, `StorageQuery`, `ToolQuery`) [runtime/launch.py:25-31]().

Agents built with the SDK interact with the kernel through typed query objects that are processed by the syscall system [runtime/launch.py:116-145]().

### Kernel-SDK Interaction Flow

*Node labels use the actual module paths and class names from the codebase, mapping the architecture description directly to code entities.*

```mermaid
graph TB
    subgraph "AIOS SDK - Cerebrum repo"
        AgentApp["Agent Application"]
        CerebrumAPIs["cerebrum.llm.apis<br/>cerebrum.memory.apis<br/>cerebrum.storage.apis<br/>cerebrum.tool.apis"]
        QueryObjs["LLMQuery / MemoryQuery<br/>StorageQuery / ToolQuery"]
    end

    subgraph "AIOS Kernel - runtime/launch.py"
        FastAPIApp["app = FastAPI()<br/>POST /query  port 8000"]
        SyscallExecutorNode["SyscallExecutor<br/>aios/syscall/syscall.py"]
        GlobalQueues["global_llm_req_queue<br/>global_memory_req_queue<br/>global_storage_req_queue<br/>global_tool_req_queue"]
        SchedNode["FIFOScheduler or RRScheduler<br/>aios/scheduler/"]
        LLMAdap["LLMAdapter<br/>aios/llm_core/adapter.py"]
        MemMgr["MemoryManager<br/>aios/memory/manager.py"]
        StorMgr["StorageManager<br/>aios/storage/storage.py"]
        ToolMgr["ToolManager<br/>aios/tool/manager.py"]
    end

    subgraph "External"
        LLMProviders["OpenAI / Anthropic / Gemini<br/>Ollama / vLLM / HuggingFace"]
        VectorDB["ChromaDB / Qdrant"]
        RedisDB["Redis"]
    end

    AgentApp --> CerebrumAPIs
    CerebrumAPIs --> QueryObjs
    QueryObjs -->|"POST /query"| FastAPIApp
    FastAPIApp --> SyscallExecutorNode
    SyscallExecutorNode -->|"create_syscall()"| GlobalQueues
    GlobalQueues --> SchedNode
    SchedNode --> LLMAdap
    SchedNode --> MemMgr
    SchedNode --> StorMgr
    SchedNode --> ToolMgr
    LLMAdap --> LLMProviders
    MemMgr --> VectorDB
    StorMgr --> VectorDB
    StorMgr --> RedisDB
```

**Sources:** [runtime/launch.py:43-67](), [runtime/launch.py:660-709](), [aios/syscall/syscall.py:31-62](), [README.md:25-29]()

---

## AIOS Kernel Internal Architecture

The kernel is organized into several subsystems that work together to process agent requests.

### Core Components

| Component | Class/Module | Purpose | Configuration |
|-----------|-------------|---------|---------------|
| **FastAPI Server** | `runtime.launch:app` | HTTP API endpoint handler | `config.yaml:server` |
| **LLM Adapter** | `aios.llm_core.adapter.LLMAdapter` | Multi-backend LLM routing and execution | `config.yaml:llms` |
| **Memory Manager** | `aios.memory.manager.MemoryManager` | Semantic memory with vector search | `config.yaml:memory` |
| **Storage Manager** | `aios.storage.storage.StorageManager` | LSFS file system with versioning | `config.yaml:storage` |
| **Tool Manager** | `aios.tool.manager.ToolManager` | MCP server for tool execution | `config.yaml:tool` |
| **Scheduler** | `aios.scheduler.fifo_scheduler.FIFOScheduler`<br/>`aios.scheduler.rr_scheduler.RRScheduler` | Request scheduling (FIFO or Round Robin) | `config.yaml:scheduler` |
| **Agent Factory** | `aios.hooks.modules.agent.useFactory` | Agent lifecycle management | `config.yaml:agent_factory` |
| **Syscall Executor** | `aios.syscall.syscall.SyscallExecutor` | Request dispatcher and lifecycle manager | N/A |

**Sources:** [runtime/launch.py:54-60](), [runtime/launch.py:147-275]()

### Component Dependency Graph

*Reflects the execution order inside `initialize_components()` at [runtime/launch.py:277-328](). Each node label shows the actual function or class name and its source file.*

```mermaid
graph TD
    ConfigMgr["config = ConfigManager()<br/>aios/config/config_manager.py"]

    ConfigMgr --> initLLM["initialize_llm_cores()<br/>runtime/launch.py:147"]
    ConfigMgr --> initStorage["initialize_storage_manager()<br/>runtime/launch.py:173"]
    ConfigMgr --> initMemory["initialize_memory_manager()<br/>runtime/launch.py:187"]
    ConfigMgr --> initTool["initialize_tool_manager()<br/>runtime/launch.py:199"]

    initLLM --> LLMAdapter["LLMAdapter<br/>aios/llm_core/adapter.py"]
    initStorage --> StorageManager["StorageManager<br/>aios/storage/storage.py"]
    initMemory --> MemoryManager["MemoryManager<br/>aios/memory/manager.py"]
    initTool --> ToolManager["ToolManager<br/>aios/tool/manager.py"]

    LLMAdapter --> initSched["initialize_scheduler()<br/>runtime/launch.py:217"]
    StorageManager --> initSched
    MemoryManager --> initSched
    ToolManager --> initSched

    initSched -->|"use_context_manager=False"| FIFOSched["FIFOScheduler<br/>aios/scheduler/fifo_scheduler.py"]
    initSched -->|"use_context_manager=True"| RRSched["RRScheduler<br/>aios/scheduler/rr_scheduler.py"]

    FIFOSched --> initFactory["initialize_agent_factory()<br/>runtime/launch.py:261"]
    RRSched --> initFactory

    initFactory --> useFactory["useFactory()<br/>returns submit_agent, await_agent_execution<br/>aios/hooks/modules/agent.py"]

    LLMAdapter --> activeComps["active_components dict<br/>runtime/launch.py:54"]
    StorageManager --> activeComps
    MemoryManager --> activeComps
    ToolManager --> activeComps
    FIFOSched --> activeComps
    RRSched --> activeComps
    useFactory --> activeComps

    activeComps --> FastAPIServer["FastAPI app ready<br/>runtime/launch.py:43<br/>localhost:8000"]
```

**Sources:** [runtime/launch.py:277-328](), [runtime/launch.py:147-275]()

---

## Request Processing Pipeline

Agents submit requests that flow through a multi-stage pipeline from the FastAPI endpoint to resource execution.

### Request Flow Architecture

```mermaid
sequenceDiagram
    participant Agent as "Agent SDK"
    participant API as "handle_query() at POST /query"
    participant SysCall as "SyscallExecutor"
    participant Queue as "global_*_req_queue"
    participant Sched as "FIFOScheduler or RRScheduler"
    participant Mgr as "LLMAdapter / MemoryManager / etc"
    participant Backend as "External Backend"

    Agent->>API: "POST /query {agent_name, query_type, query_data}"
    API->>SysCall: "execute_request(agent_name, query)"
    SysCall->>SysCall: "create_syscall(agent_name, query)"
    Note over SysCall: "Wraps in LLMSyscall, MemorySyscall,<br/>StorageSyscall, or ToolSyscall"
    SysCall->>Queue: "global_*_req_queue_add_message(syscall)"
    SysCall->>SysCall: "syscall.start() + syscall.join()"
    Note over SysCall: "Blocks on syscall.event.wait()"

    loop "Scheduler polling loop"
        Sched->>Queue: "get_*_syscall()"
        Queue-->>Sched: "syscall object"
        Sched->>Sched: "syscall.set_status('executing')"
        Sched->>Mgr: "execute_llm_syscalls() or address_request()"
        Mgr->>Backend: "API call / DB query / file operation"
        Backend-->>Mgr: "Response"
        Mgr-->>Sched: "Result"
        Sched->>SysCall: "syscall.set_response() + syscall.event.set()"
    end

    SysCall-->>API: "response dict"
    API-->>Agent: "HTTP Response"
```

**Sources:** [runtime/launch.py:660-709](), [aios/syscall/syscall.py:63-151]()

### Syscall Types and Queue Mapping

| Query Type | Syscall Class | Queue Function | Manager Method | File Reference |
|------------|--------------|----------------|----------------|----------------|
| `LLMQuery` | `LLMSyscall` | `global_llm_req_queue_add_message()` | `LLMAdapter.execute_llm_syscalls()` | [runtime/launch.py:133]() |
| `MemoryQuery` | `MemorySyscall` | `global_memory_req_queue_add_message()` | `MemoryManager.address_request()` | [runtime/launch.py:136]() |
| `StorageQuery` | `StorageSyscall` | `global_storage_req_queue_add_message()` | `StorageManager.address_request()` | [runtime/launch.py:135]() |
| `ToolQuery` | `ToolSyscall` | `global_tool_req_queue_add_message()` | `ToolManager.address_request()` | [runtime/launch.py:134]() |

**Sources:** [runtime/launch.py:123-145](), [aios/syscall/syscall.py:31-62]()

### Scheduling Strategies

The kernel supports two scheduling strategies configured via `config.yaml` or programmatically in `initialize_scheduler()` [runtime/launch.py:217-259]():

**FIFO Scheduler (`FIFOScheduler`)**
- Processes requests in first-in-first-out order [aios/hooks/modules/scheduler.py:19]().
- Batches LLM requests with configurable `batch_interval`.
- Memory, Storage, and Tool requests processed individually.
- No context management or time-slicing.
- Best for: Sequential workloads, maximum throughput.

**Round Robin Scheduler (`RRScheduler`)**
- Time-slices each request [aios/hooks/modules/scheduler.py:20]().
- Uses `SimpleContextManager` for LLM generation interruption/resumption [runtime/launch.py:157]().
- Enables concurrent agent execution.
- Best for: Interactive workloads, fairness among agents.

**Sources:** [runtime/launch.py:218-259](), [aios/hooks/modules/scheduler.py:19-20]()

---

## System Initialization Flow

The kernel follows a strict initialization sequence to ensure proper component dependencies.

### Initialization Sequence

```mermaid
graph TD
    Start["uvicorn runtime.launch:app<br/>--host 0.0.0.0 --port 8000"]
    
    Start --> LoadEnv["Load .env<br/>dotenv.load_dotenv()"]
    LoadEnv --> LoadConfig["Load config.yaml<br/>ConfigManager.refresh()"]
    
    LoadConfig --> InitLLM["initialize_llm_cores()<br/>runtime.launch:147-171"]
    
    InitLLM --> APIKeys["Setup API Keys<br/>LLMAdapter._setup_api_keys()"]
    
    APIKeys --> InitModels["Initialize LLM Backends<br/>LLMAdapter._initialize_llms()"]
    
    InitModels --> SetupRouter["Setup Router<br/>SequentialRouting or SmartRouting"]
    
    SetupRouter --> InitStorage["initialize_storage_manager()<br/>runtime.launch:173-185"]
    
    InitStorage --> InitMem["initialize_memory_manager()<br/>runtime.launch:187-197"]
    
    InitMem --> InitTool["initialize_tool_manager()<br/>runtime.launch:199-215"]
    
    InitTool --> StartMCP["Start MCP Server<br/>ToolManager._start_mcp_server()"]
    
    StartMCP --> InitSched["initialize_scheduler()<br/>runtime.launch:217-259"]
    
    InitSched --> ChooseSched{"use_context_manager?"}
    
    ChooseSched -->|"True"| RRSched["RRScheduler<br/>aios.scheduler.rr_scheduler"]
    ChooseSched -->|"False"| FIFOSched["FIFOScheduler<br/>aios.scheduler.fifo_scheduler"]
    
    RRSched --> StartSched["scheduler.start()"]
    FIFOSched --> StartSched
    
    StartSched --> InitFactory["initialize_agent_factory()<br/>runtime.launch:261-275"]
    
    InitFactory --> StoreComponents["Store in active_components<br/>runtime.launch:54-60"]
    
    StoreComponents --> Ready["Server Ready<br/>localhost:8000"]
```

**Sources:** [runtime/launch.py:277-328](), [runtime/launch.py:42-45]()

### Configuration Sources

The kernel loads configuration from multiple sources with the following precedence:

1. **`config.yaml`**: Primary configuration file.
2. **Environment Variables**: Loaded from `.env` file via `load_dotenv()` [runtime/launch.py:43]().
3. **API Key Fallback**: Environment variables like `OPENAI_API_KEY` override config values [.env.example:1-6]().

**Sources:** [runtime/launch.py:41-43](), [.env.example:1-6]()

---

## Deployment Topology

AIOS supports multiple deployment modes that separate or combine the Agent UI Machine (AUM), Agent Development Machine (ADM), Agent Running Machine (ARM), and Agent Hub Machine (AHM).

### Mode 1: Local Kernel Mode

```mermaid
graph LR
    subgraph "Machine A (AUM + ADM + ARM)"
        Agent["Agent Application"]
        SDK["AIOS SDK (Cerebrum)"]
        Kernel["AIOS Kernel<br/>localhost:8000"]
    end
    
    subgraph "Machine B (AHM)"
        Hub["Agent Hub<br/>app.aios.foundation"]
    end
    
    Agent --> SDK
    SDK --> Kernel
    Agent -.->|"Download Agents"| Hub
```

In this mode, agents and the kernel run on the same machine [README.md:70-79]().

### Mode 2: Remote Kernel Mode

```mermaid
graph LR
    subgraph "Machine B (AUM + ADM)"
        Agent["Agent Application"]
        SDK["AIOS SDK (Cerebrum)"]
    end
    
    subgraph "Machine A (ARM)"
        Kernel["AIOS Kernel<br/>remote:8000"]
    end
    
    subgraph "Machine C (AHM)"
        Hub["Agent Hub<br/>app.aios.foundation"]
    end
    
    Agent --> SDK
    SDK -->|"HTTP API"| Kernel
    Agent -.->|"Download Agents"| Hub
```

In this mode, the kernel runs on a powerful server while agents run on resource-restricted devices [README.md:80-89]().

---

## API Endpoints

The FastAPI server exposes HTTP endpoints for agent interaction and system management [runtime/launch.py:45]().

### Core Endpoints

| Endpoint | Method | Purpose | Handler Function |
|----------|--------|---------|------------------|
| `/status` | GET | Check server status and component health | `get_server_status()` |
| `/query` | POST | Submit agent requests (LLM/Memory/Storage/Tool) | `handle_query()` |
| `/core/refresh` | POST | Reload configuration and reinitialize components | `refresh_configuration()` |
| `/core/status` | GET | Get status of all core components | `get_status()` |
| `/agents/submit` | POST | Submit agent for execution | `submit_agent()` |
| `/agents/ps` | GET | List all agent processes | `list_agent_processes()` |

**Sources:** [runtime/launch.py:352-623](), [runtime/launch.py:660-709]()

### Request/Response Flow Example

For an LLM query:

1. Agent sends `POST /query` with `query_type: "llm"` [runtime/launch.py:120]().
2. `handle_query()` converts query data to `LLMQuery` [runtime/launch.py:133]().
3. `execute_request()` from `SyscallExecutor` adds the request to the queue [runtime/launch.py:69]().
4. Scheduler processes request via `LLMAdapter`.
5. API returns the result to the agent.

**Sources:** [runtime/launch.py:660-709](), [runtime/launch.py:116-145]()

---

## Summary

AIOS's architecture achieves separation of concerns through its two-layer design:

**Kernel Layer**: Manages shared resources, schedules requests, and provides a unified API for agent access to LLMs, memory, storage, and tools.

**SDK Layer**: Provides agent development abstractions and handles communication with the kernel.

The request processing pipeline uses typed syscalls, global queues, and pluggable schedulers to enable concurrent agent execution.

**Sources:** [README.md:14-29](), [runtime/launch.py:1-709]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/scheduler/fifo_scheduler.py](aios/scheduler/fifo_scheduler.py)
- [aios/scheduler/rr_scheduler.py](aios/scheduler/rr_scheduler.py)
- [requirements.txt](requirements.txt)

</details>



This page is a concise reference for every major component in the AIOS Kernel. Each entry includes a one-line description, the primary code location, and links to the deeper page where that subsystem is documented in full.

This page covers the *kernel-side* components only. For the agent-side SDK that communicates with these components, see the agent development section ([§5](5)). For deployment and configuration specifics, see [§4](4).

---

## Component Map

The AIOS Kernel is a FastAPI server process (`runtime/launch.py`) that owns six subsystem instances. Agents communicate with the kernel over HTTP; the kernel dispatches work through a scheduler into the four resource managers.

**AIOS Kernel Component Relationships**

```mermaid
graph TD
    SDK["Cerebrum SDK (agent process)"]
    KernelAPI["FastAPI app\nruntime/launch.py"]
    SysCallExec["SyscallExecutor\naios/syscall/syscall.py"]
    Scheduler["Scheduler\nFIFOScheduler / RRScheduler"]
    LLMQ["LLMRequestQueue"]
    MemQ["MemoryRequestQueue"]
    StoQ["StorageRequestQueue"]
    ToolQ["ToolRequestQueue"]
    LLMAdapter["LLMAdapter\naios/llm_core/adapter.py"]
    MemMgr["MemoryManager\naios/memory/manager.py"]
    StoMgr["StorageManager\naios/storage/storage.py"]
    ToolMgr["ToolManager\naios/tool/manager.py"]
    CtxMgr["SimpleContextManager\naios/context/simple_context.py"]
    CfgMgr["ConfigManager\naios/config/config_manager.py"]

    SDK -- "POST /query" --> KernelAPI
    KernelAPI --> SysCallExec
    SysCallExec --> LLMQ
    SysCallExec --> MemQ
    SysCallExec --> StoQ
    SysCallExec --> ToolQ
    LLMQ --> Scheduler
    MemQ --> Scheduler
    StoQ --> Scheduler
    ToolQ --> Scheduler
    Scheduler --> LLMAdapter
    Scheduler --> MemMgr
    Scheduler --> StoMgr
    Scheduler --> ToolMgr
    LLMAdapter --> CtxMgr
    CfgMgr -.->|"config at startup / refresh"| KernelAPI
```

Sources: [runtime/launch.py:1-80](), [aios/syscall/syscall.py:31-120](), [aios/scheduler/fifo_scheduler.py:33-98]()

---

## Component Summary Table

| Component | Class | Source File | One-Line Description |
|---|---|---|---|
| **LLM Core** | `LLMAdapter` | `aios/llm_core/adapter.py` | Abstraction layer over all LLM backends; routes requests, handles parallelism |
| **Memory Manager** | `MemoryManager` / `BaseMemoryManager` | `aios/memory/manager.py`, `aios/memory/base.py` | CRUD + semantic retrieval of `MemoryNote` objects via vector DB |
| **Storage Manager** | `StorageManager` | `aios/storage/storage.py` | File system operations with optional vector-DB indexing (LSFS) |
| **Tool Manager** | `ToolManager` | `aios/tool/manager.py` | Executes tool calls; manages the MCP server subprocess |
| **Scheduler** | `FIFOScheduler` / `RRScheduler` | `aios/scheduler/fifo_scheduler.py`, `aios/scheduler/rr_scheduler.py` | Drains request queues and dispatches syscalls to resource managers |
| **Context Manager** | `SimpleContextManager` | `aios/context/simple_context.py` | Saves/resumes mid-generation LLM state for time-sliced scheduling |
| **Config Manager** | `config` (singleton) | `aios/config/config_manager.py` | Reads `aios/config/config.yaml`; provides typed accessors to all subsystems |
| **SyscallExecutor** | `SyscallExecutor` | `aios/syscall/syscall.py` | Wraps incoming HTTP queries as typed syscall objects and enqueues them |
| **Request Queues** | `LLMRequestQueue`, etc. | `aios/hooks/types/` | Thread-safe `Queue` instances separating agent submission from scheduler consumption |
| **Agent Factory** | `useFactory` hook | `aios/hooks/modules/agent.py` | `ThreadPoolExecutor` that submits and tracks agent execution futures |

---

## LLM Core

**Class:** `LLMAdapter` — [aios/llm_core/adapter.py:60-144]()

`LLMAdapter` is the single entry point for all LLM inference inside the kernel. It initializes one or more backend instances from the `llms` list in `config.yaml`, sets up API keys from config or environment, and applies a routing strategy to every batch of `LLMSyscall` requests.

**Backend initialization and routing**

```mermaid
flowchart LR
    Config["config.yaml\nllms.models[]"]
    LLMAdapter["LLMAdapter.__init__"]
    HfLocal["HfLocalBackend\n(hflocal)"]
    OpenAIClient["openai.OpenAI client\n(openai / vllm)"]
    LiteLLMStr["LiteLLM completion()\n(anthropic / gemini / groq / ollama)"]
    SeqRoute["SequentialRouting\naios/llm_core/routing.py"]
    SmartRoute["SmartRouting\naios/llm_core/routing.py"]

    Config --> LLMAdapter
    LLMAdapter -->|"backend == hflocal"| HfLocal
    LLMAdapter -->|"backend == openai"| OpenAIClient
    LLMAdapter -->|"backend == litellm-based"| LiteLLMStr
    LLMAdapter -->|"strategy == Sequential"| SeqRoute
    LLMAdapter -->|"strategy == Smart"| SmartRoute
```

Key methods:

| Method | Purpose |
|---|---|
| `_setup_api_keys()` | Reads providers from config; sets `OPENAI_API_KEY`, `GEMINI_API_KEY`, etc. in `os.environ` [aios/llm_core/adapter.py:145-179]() |
| `_initialize_llms()` | Iterates `llm_configs` to create `LLMConfig` objects and initialize backends [aios/llm_core/adapter.py:180-210]() |
| `execute_llm_syscalls(llm_syscalls)` | Entry point for batch execution; utilizes `ThreadPoolExecutor` for concurrent model calls |
| `execute_llm_syscall(llm_syscall)` | Routes a single syscall to the appropriate backend based on the router strategy |

For supported backends in detail, see [§3.1.1](3.1.1). For routing strategies, see [§3.1.2](3.1.2).

Sources: [aios/llm_core/adapter.py:60-224](), [aios/llm_core/routing.py:1-50]()

---

## Memory Manager

**Classes:** `MemoryManager` ([aios/memory/manager.py]()) · `BaseMemoryManager` ([aios/memory/base.py]())

`MemoryManager` acts as a facade. Real logic is implemented in `BaseMemoryManager`, which dispatches requests to pluggable retrievers like `ChromaRetriever` or `QdrantRetriever`.

**Memory operation dispatch**

```mermaid
flowchart TD
    MemSyscall["MemorySyscall\n.query.operation_type"]
    AddrReq["BaseMemoryManager.address_request()"]
    AddMem["add_memory(MemoryNote)"]
    RemMem["remove_memory(memory_id)"]
    UpdMem["update_memory(MemoryNote)"]
    GetMem["get_memory(memory_id)"]
    RetMem["retrieve_memory(MemoryQuery)"]
    Chroma["ChromaRetriever\naios/memory/retrievers.py"]
    Qdrant["QdrantRetriever\naios/memory/retrievers.py"]

    MemSyscall --> AddrReq
    AddrReq -->|"add_memory"| AddMem
    AddrReq -->|"remove_memory"| RemMem
    AddrReq -->|"update_memory"| UpdMem
    AddrReq -->|"get_memory"| GetMem
    AddrReq -->|"retrieve_memory"| RetMem
    AddMem --> Chroma
    AddMem --> Qdrant
    RetMem --> Chroma
    RetMem --> Qdrant
```

The active backend is determined by the `VECTOR_DB_BACKEND` configuration, typically switching between `chroma` and `qdrant`.

For detailed operation semantics and vector DB integration, see [§3.2](3.2).

Sources: [aios/memory/base.py:17-122](), [aios/memory/manager.py:1-44](), [aios/memory/retrievers.py:26-132]()

---

## Storage Manager

**Class:** `StorageManager` — `aios/storage/storage.py`

`StorageManager.address_request()` is the single dispatch point for all storage syscalls. It routes the `StorageSyscall` to the underlying **LSFS (Local Semantic File System)**.

Supported operation types:

| Operation | Description |
|---|---|
| `sto_create_file` | Create a new file in the semantic space |
| `sto_create_directory` | Create a directory |
| `sto_write` | Write content with version tracking |
| `sto_retrieve` | Semantic retrieval of file content via vector indexing |
| `sto_rollback` | Restore a previous version via Redis-backed history |
| `sto_share` | Manage file permissions between agents |
| `sto_mount` | Mount external directories into the AIOS namespace |

For LSFS internals and per-operation parameters, see [§3.3](3.3).

Sources: [aios/storage/storage.py:1-50](), [requirements.txt:17-18]()

---

## Tool Manager

**Class:** `ToolManager` — [aios/tool/manager.py:16-119]()

`ToolManager` executes tool calls and manages the MCP (Model Context Protocol) server. It uses a `tool_conflict_map` and a `threading.Lock` to ensure thread-safe execution of tools that might have side effects.

```mermaid
flowchart LR
    ToolSyscall["ToolSyscall\n.query.tool_calls"]
    AddrReq["ToolManager.address_request()"]
    Lock["tool_conflict_map_lock"]
    AutoTool["AutoTool.from_preloaded()\ncerebrum.interface"]
    ToolRun["tool.run(params)"]
    MCPServer["mcp_server.py\n(subprocess)"]

    ToolSyscall --> AddrReq
    AddrReq --> Lock
    Lock --> AutoTool
    AutoTool --> ToolRun
    MCPServer -.->|"started via Popen at __init__"| AddrReq
```

Key methods:
- `address_request(syscall)`: Parses `tool_calls`, acquires locks, and executes tools [aios/tool/manager.py:61-103]().
- `_start_mcp_server()`: Spawns the MCP server process [aios/tool/manager.py:105-112]().
- `cleanup()`: Gracefully terminates the MCP server [aios/tool/manager.py:114-119]().

Sources: [aios/tool/manager.py:16-119]()

---

## Scheduler

**Classes:** `FIFOScheduler` ([aios/scheduler/fifo_scheduler.py:33-98]()) · `RRScheduler` ([aios/scheduler/rr_scheduler.py:32-60]())

The kernel supports two scheduling strategies. `FIFOScheduler` processes tasks in arrival order, while `RRScheduler` uses time-slicing for LLM requests.

**Scheduler differences:**

| Property | `FIFOScheduler` | `RRScheduler` |
|---|---|---|
| LLM Batching | Batches requests based on `batch_interval` [aios/scheduler/fifo_scheduler.py:70-100]() | No batching; processes one-by-one with time slices |
| Time Slicing | None | Uses `time_slice` (default 1s) [aios/scheduler/rr_scheduler.py:48-60]() |
| Context Usage | Not utilized | Integrates with `SimpleContextManager` for state snapshots |

Both schedulers run separate threads for `process_llm_requests`, `process_memory_requests`, `process_storage_requests`, and `process_tool_requests`.

Sources: [aios/scheduler/fifo_scheduler.py:33-220](), [aios/scheduler/rr_scheduler.py:32-210]()

---

## Context Manager

**Class:** `SimpleContextManager` — [aios/context/simple_context.py:16-443]()

The `SimpleContextManager` is responsible for saving and restoring the state of LLM generations. This is critical for the `RRScheduler` to perform context switches between agents sharing local LLM resources.

Key features:
- **Snapshotting**: Captures `past_key_values` for local Transformers models [aios/context/simple_context.py:180-250]().
- **Interruption**: Allows `generate_response_with_interruption` to stop generation when a `time_limit` is reached.

Sources: [aios/context/simple_context.py:16-443]()

---

## Config Manager

**Object:** `config` (singleton) — `aios/config/config_manager.py`

The `ConfigManager` reads `config.yaml` and provides a centralized API for all components to access settings.

| YAML Section | Accessor |
|---|---|
| `llms` | `config.get_llms_config()` |
| `api_keys` | `config.get_api_key(provider)` [aios/llm_core/adapter.py:167-168]() |
| `router` | `config.get_router_config()` [aios/llm_core/adapter.py:128-143]() |
| `scheduler` | `config.get_scheduler_config()` |

Sources: [aios/llm_core/adapter.py:128-178](), [aios/config/config_manager.py:1-50]()

---

## SyscallExecutor and Request Queues

**Class:** `SyscallExecutor` — [aios/syscall/syscall.py:31-120]()

`SyscallExecutor` converts incoming `LLMQuery`, `MemoryQuery`, `StorageQuery`, or `ToolQuery` into thread-safe syscall objects and places them into the appropriate `RequestQueue`.

**Queue structure:**
- `LLMRequestQueue`: Typed queue for LLM operations.
- `MemoryRequestQueue`: Typed queue for memory operations.
- `StorageRequestQueue`: Typed queue for storage operations.
- `ToolRequestQueue`: Typed queue for tool operations.

Sources: [aios/syscall/syscall.py:31-120](), [aios/hooks/types/llm.py:1-10](), [aios/hooks/types/memory.py:1-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [aios/utils/__init__.py](aios/utils/__init__.py)
- [aios/utils/commands/launch.py](aios/utils/commands/launch.py)
- [install/install.sh](install/install.sh)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)

</details>



This page covers the end-to-end process of installing AIOS, configuring API keys, launching the kernel, and submitting a first agent. It focuses on the operational steps needed to get a working AIOS instance running. For background on what the kernel does internally, see the [AIOS Kernel](#2) section. For full CLI reference, see [CLI Commands](#4.4). For configuration file structure, see [Configuration System](#4.1).

---

## Prerequisites

| Requirement | Details |
|---|---|
| Python | 3.10 or 3.11 only (enforced by `install.sh`) |
| Git | Required to clone the repository |
| Internet access | Required for initial install and cloud LLM providers |
| Ollama (optional) | Required for local model inference without GPU |

---

## Installation

The canonical installation method uses [install/install.sh](), which automates the following steps:

**Install flow diagram**

```mermaid
flowchart TD
    A["bash install/install.sh"] --> B["Check Python 3.10 or 3.11"]
    B --> C["mkdir $HOME/.aios-1"]
    C --> D["git clone AIOS into $HOME/.aios-1/src"]
    D --> E["python -m venv $HOME/.aios-1/venv"]
    E --> F["pip install -r requirements.txt"]
    F --> G["touch $HOME/.aios-1/.env"]
    G --> H["Write aios script to $HOME/.local/bin/aios"]
    H --> I["chmod +x $HOME/.local/bin/aios"]
```

Sources: [install/install.sh:1-60]()

Run the installer from the repository root:

```bash
bash install/install.sh
```

After the script completes, the `aios` command is available in your shell. The installer adds `$HOME/.local/bin` to `PATH` by appending to `~/.bashrc` and `~/.zshrc` if the directory is not already present [install/install.sh:13-18]().

**Installation directory layout**

| Path | Purpose |
|---|---|
| `~/.aios-1/` | Root installation directory (`INSTALL_DIR`) |
| `~/.aios-1/src/` | Cloned AIOS source code |
| `~/.aios-1/venv/` | Python virtual environment |
| `~/.aios-1/.env` | API keys and environment variables |
| `~/.aios-1/server.pid` | PID of the running kernel process (`PID_FILE`) |
| `~/.aios-1/server.log` | Kernel stdout/stderr log |
| `~/.local/bin/aios` | The `aios` CLI entry point |

Sources: [install/install.sh:4-6](), [install/install.sh:86-119]()

---

## Configuring API Keys

API keys are stored in `~/.aios-1/.env` and loaded into the environment before the kernel starts. The `aios env` subcommands manage this file.

**Supported API key names**

| Variable | Provider |
|---|---|
| `OPENAI_API_KEY` | OpenAI |
| `GEMINI_API_KEY` | Google Gemini |
| `GROQ_API_KEY` | Groq |
| `ANTHROPIC_API_KEY` | Anthropic |
| `HF_AUTH_TOKEN` | HuggingFace Authentication |
| `HF_HOME` | HuggingFace model cache path (optional) |

Sources: [aios/utils/commands/launch.py:7-13](), [aios/config/config.yaml.example:4-11]()

**Setting a key using the `aios` CLI:**

```bash
aios env set OPENAI_API_KEY sk-...
```

This invokes `handle_env_command` in [aios/utils/commands/launch.py:15-54](), which writes the key to `~/.aios-1/.env` in `KEY=VALUE` format.

**Listing configured keys:**

```bash
aios env list
```

Values are masked; only the variable names are printed [aios/utils/commands/launch.py:18-25]().

**Alternative: shell env vars**

`ConfigManager.get_api_key` ([aios/config/config_manager.py:109-150]()) checks `config.yaml` first, then falls back to the corresponding OS environment variable. If you export keys in your shell before starting the kernel, they will be used automatically without writing to `.env`.

**API key resolution order**

```mermaid
flowchart LR
    A["ConfigManager.get_api_key(provider)"] --> B["Check aios/config/config.yaml [api_keys]"]
    B -- "Found" --> E["Return key"]
    B -- "Not found" --> C["Check os.environ [env_var_map]"]
    C -- "Found" --> E
    C -- "Not found" --> F["Return None"]
```

Sources: [aios/config/config_manager.py:109-150]()

---

## Launching the Kernel

There are two ways to start the kernel.

### Option 1: `aios start` (recommended for installed users)

```bash
aios start
```

This activates the virtual environment, loads `~/.aios-1/.env`, and runs the following command via `nohup` [install/install.sh:114-116]():

```bash
uvicorn runtime.kernel:app --reload
```

The process is backgrounded and its PID is written to `~/.aios-1/server.pid`. Logs go to `~/.aios-1/server.log` [install/install.sh:116-117]().

### Option 2: `launch_kernel.sh` (for development)

```bash
bash runtime/launch_kernel.sh
```

This runs `python -m runtime.launch` ([runtime/launch_kernel.sh:1-1]()) directly in the foreground. This is the preferred option when working in the cloned repository without going through the installer.

**Kernel startup sequence**

```mermaid
sequenceDiagram
    participant "aios start / launch_kernel.sh" as CLI
    participant "uvicorn" as UV
    participant "runtime.kernel:app" as APP
    participant "ConfigManager" as CFG
    participant "Resource Managers" as RM
    CLI->>UV: "spawn process"
    UV->>APP: "load FastAPI application"
    APP->>CFG: "ConfigManager() [__init__]"
    CFG->>CFG: "load_config(config.yaml)"
    APP->>RM: "initialize LLMAdapter, MemoryManager, etc."
    APP-->>CLI: "listening on port 8000"
```

Sources: [install/install.sh:116-116](), [runtime/launch_kernel.sh:1-1](), [aios/config/config_manager.py:37-48]()

---

## Verifying the Kernel is Running

Once the kernel is up, check its status:

```bash
curl http://localhost:8000/core/status
```

A healthy kernel returns a JSON response. You can also check which LLMs are loaded:

```bash
curl http://localhost:8000/core/llms/list
```

For full documentation of all endpoints, see [API Endpoints](#2.5).

---

## Refreshing Configuration

If you update API keys or `config.yaml` while the kernel is running, apply changes without restarting:

```bash
aios refresh
```

This calls `handle_refresh_command` ([aios/utils/commands/launch.py:56-105]()), which:
1. Calls `config.refresh()` ([aios/config/config_manager.py:103-107]()) to reload `config.yaml`.
2. POSTs to `http://<host>:<port>/core/refresh` to notify the running kernel to reload its internal state [aios/utils/commands/launch.py:89-95]().

Sources: [aios/utils/commands/launch.py:56-105](), [aios/config/config_manager.py:103-107]()

---

## Submitting a First Agent

With the kernel running, you can submit an agent via the `/agents/submit` endpoint. Agents are written using the Cerebrum SDK and submitted as HTTP requests to the kernel.

A minimal agent submission using `curl`:

```bash
curl -X POST http://localhost:8000/agents/submit \
  -H "Content-Type: application/json" \
  -d '{"agent_name": "example/demo_agent", "task": "Summarize the latest news"}'
```

Poll the agent's status using the returned process ID:

```bash
curl http://localhost:8000/agents/<process_id>/status
```

For the full agent execution lifecycle, see [Agent Execution](#5.2).

---

## Quick-Start Sequence Summary

**End-to-end flow from install to first agent**

```mermaid
flowchart TD
    INSTALL["bash install/install.sh"] --> SETKEY["aios env set OPENAI_API_KEY sk-..."]
    SETKEY --> START["aios start"]
    START --> VERIFY["curl http://localhost:8000/core/status"]
    VERIFY --> SUBMIT["POST /agents/submit"]
    SUBMIT --> POLL["GET /agents/{id}/status"]
```

Sources: [install/install.sh:86-119](), [aios/utils/commands/launch.py:107-128]()

---

## Stopping and Uninstalling

| Command | Effect |
|---|---|
| `aios stop` | Kills the process in `server.pid`; removes the PID file [install/install.sh:121-130] |
| `aios restart` | `stop` then `start` [install/install.sh:132-136] |
| `aios update` | Pulls latest git changes, reinstalls deps, restarts [install/install.sh:138-193] |
| `aios clean` | Removes `~/.aios-1/` and `~/.local/bin/aios` [install/install.sh:195-211] |

Sources: [install/install.sh:121-211]()

---

# Page: AIOS Kernel

# AIOS Kernel

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/syscall/syscall.py](aios/syscall/syscall.py)
- [runtime/launch.py](runtime/launch.py)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)

</details>



This page describes the role and internal structure of the AIOS Kernel as a whole. It covers what the kernel process is, which components it owns, how those components relate to each other at startup, and how agent requests flow through the system at a high level. For deep dives into individual subsystems, see the child pages:

- Kernel launch and API endpoints → [Kernel Architecture](#2.1) and [API Endpoints](#2.5)
- How agent system calls are dispatched → [System Call Mechanism](#2.2)
- Scheduling behavior → [Scheduler](#2.3)
- Per-type request queues → [Request Queues](#2.4)
- Resource managers (LLM, Memory, Storage, Tool) → [Resource Management](#3)

---

## What the Kernel Is

The AIOS Kernel is a **FastAPI HTTP server** that acts as an operating-system-like abstraction layer for LLM-based agents. It owns four resource managers (LLM, Memory, Storage, Tool), a scheduler that dispatches work from per-type request queues, and an agent factory for executing agent code.

Agents do not call resource managers directly. Instead, they issue **system calls** over HTTP to the kernel's `/query` endpoint (via the [Cerebrum SDK](https://github.com/agiresearch/Cerebrum)). The kernel queues, schedules, and executes those calls, then returns results.

The kernel entry point is `runtime/launch.py`, which defines the FastAPI `app` object and the component initialization logic.

> For agent development using the Cerebrum SDK, see [Agent Development](#5).  
> For configuration and deployment, see [Configuration and Deployment](#4).

**Sources:** [runtime/launch.py:1-68](), [aios/syscall/syscall.py:34-46]()

---

## Core Components

The kernel initializes six components at startup, in dependency order:

| Component | Class / Module | Role |
|---|---|---|
| LLM Core | `LLMAdapter` (`aios/llm_core/adapter.py`) | Routes LLM inference requests to configured backends |
| Storage Manager | `StorageManager` (`aios/storage/`) | Manages file-system and vector-DB storage |
| Memory Manager | `MemoryManager` / `BaseMemoryManager` (`aios/memory/`) | Manages agent memory notes and semantic retrieval |
| Tool Manager | `ToolManager` (`aios/tool/manager.py`) | Executes tool calls via MCP server |
| Scheduler | `FIFOScheduler` or `RRScheduler` | Polls request queues and dispatches to resource managers |
| Agent Factory | `useFactory` hook (`aios/hooks/modules/agent.py`) | Submits agents to a `ThreadPoolExecutor` for execution |

All live references are stored in the `active_components` dict defined at module level in `runtime/launch.py`.

**Sources:** [runtime/launch.py:56-62](), [runtime/launch.py:149-270](), [aios/syscall/syscall.py:34-46]()

---

## Component Ownership Diagram

**Figure: Kernel process component ownership**

```mermaid
graph TD
    app["FastAPI app\n(runtime/launch.py)"]
    active_components["active_components dict"]
    llm["LLMAdapter\n(aios/llm_core/adapter.py)"]
    storage["StorageManager\n(aios/storage/)"]
    memory["MemoryManager\n(aios/memory/)"]
    tool["ToolManager\n(aios/tool/manager.py)"]
    scheduler["FIFOScheduler or RRScheduler\n(aios/scheduler/)"]
    factory["useFactory\n(aios/hooks/modules/agent.py)"]
    queues["4 Request Queues\n(aios/hooks/stores/_global)"]

    app --> active_components
    active_components --> llm
    active_components --> storage
    active_components --> memory
    active_components --> tool
    active_components --> scheduler
    active_components --> factory

    scheduler -->|"polls"| queues
    scheduler -->|"dispatches"| llm
    scheduler -->|"dispatches"| storage
    scheduler -->|"dispatches"| memory
    scheduler -->|"dispatches"| tool
```

**Sources:** [runtime/launch.py:56-62](), [runtime/launch.py:219-259](), [aios/syscall/syscall.py:116-129]()

---

## Initialization Sequence

The function `initialize_components()` in `runtime/launch.py` runs during the application startup. It follows a strict ordering because some components depend on others:

```
1. Read config (ConfigManager)
2. initialize_llm_cores()      → LLMAdapter
3. initialize_storage_manager() → StorageManager
4. initialize_memory_manager()  → MemoryManager   (depends on storage)
5. initialize_tool_manager()    → ToolManager
6. initialize_scheduler()       → FIFOScheduler or RRScheduler
                                   (scheduler.start() called here)
7. initialize_agent_factory()   → useFactory hook
```

Scheduler selection: if `use_context_manager: True` is configured, `rr_scheduler_nonblock` is used; otherwise `fifo_scheduler_nonblock` is used. Both are imported from `aios.hooks.modules.scheduler`.

**Sources:** [runtime/launch.py:19-20](), [runtime/launch.py:219-259](), [runtime/launch.py:277-328]()

---

## Agent Request Flow

**Figure: End-to-end flow from agent SDK call to resource manager response**

```mermaid
sequenceDiagram
    participant Agent as "Agent (Cerebrum SDK)"
    participant Endpoint as "POST /query\n(runtime/launch.py)"
    participant Executor as "SyscallExecutor\n(aios/syscall/syscall.py)"
    participant Queue as "Global Request Queue\n(aios/hooks/stores/_global)"
    participant Scheduler as "FIFOScheduler / RRScheduler\n(aios/scheduler/)"
    participant Manager as "LLM / Memory / Storage / Tool Manager"

    Agent->>Endpoint: HTTP POST with QueryRequest
    Endpoint->>Executor: execute_request(agent_name, query)
    Executor->>Executor: create_syscall() → LLMSyscall / MemorySyscall / etc.
    Executor->>Queue: global_llm_req_queue_add_message(syscall)
    Executor->>Executor: syscall.start(); syscall.join() (blocks)
    Scheduler->>Queue: polls messages
    Scheduler->>Manager: address_request(syscall)
    Manager-->>Scheduler: response
    Scheduler->>Scheduler: syscall.set_response(response); syscall.event.set()
    Executor-->>Endpoint: returns completed_response dict
    Endpoint-->>Agent: HTTP response
```

**Sources:** [runtime/launch.py:660-685](), [aios/syscall/syscall.py:69-159](), [aios/syscall/syscall.py:101-131]()

---

## The Four Syscall Types

Each query type maps to a specific syscall class and a specific global queue managed by the `SyscallExecutor`:

| `query_type` | Syscall Class | Queue Add Function |
|---|---|---|
| `"llm"` | `LLMSyscall` | `global_llm_req_queue_add_message` |
| `"memory"` | `MemorySyscall` | `global_memory_req_queue_add_message` |
| `"storage"` | `StorageSyscall` | `global_storage_req_queue_add_message` |
| `"tool"` | `ToolSyscall` | `global_tool_req_queue_add_message` |

Syscall type is determined by the type of the `query` object (`LLMQuery`, `MemoryQuery`, `StorageQuery`, `ToolQuery`) inside `SyscallExecutor.create_syscall()`.

**Sources:** [aios/syscall/syscall.py:55-67](), [aios/syscall/syscall.py:116-129](), [runtime/launch.py:118-122]()

---

## Scheduler Selection

| Config | Scheduler Used | LLM Dispatch Style |
|---|---|---|
| `use_context_manager: false` | `fifo_scheduler_nonblock` | Batched or FIFO processing of requests |
| `use_context_manager: true` | `rr_scheduler_nonblock` | Round-robin with potential time-slicing |

Memory, Storage, and Tool requests are processed individually in both schedulers via the same `_execute_syscall()` pattern calling the manager's dispatch logic.

**Sources:** [runtime/launch.py:19-20](), [runtime/launch.py:228-241]()

---

## Process Tracking

When an agent is submitted via `POST /agents/submit`, the kernel tracks the execution lifecycle. The `AgentSubmit` model accepts an `agent_id` and `agent_config`. The kernel provides endpoints like `/agents/{agent_id}/status` to track progress and `/agents/ps` to list active agent processes.

**Sources:** [runtime/launch.py:114-116](), [runtime/launch.py:461-483](), [runtime/launch.py:526-531]()

---

## Key Files at a Glance

| File | Purpose |
|---|---|
| `runtime/launch.py` | FastAPI app, component initialization, and all HTTP endpoints |
| `aios/syscall/syscall.py` | `SyscallExecutor` — handles syscall creation, queueing, and synchronization |
| `aios/hooks/modules/scheduler.py` | Entry point for non-blocking FIFO and Round Robin schedulers |
| `aios/hooks/stores/_global.py` | Global request queue management (LLM, Memory, Storage, Tool) |
| `aios/config/config_manager.py` | Singleton for managing kernel-wide configuration |
| `aios/hooks/modules/agent.py` | `useFactory` hook for agent execution and management |

**Sources:** [runtime/launch.py:14-23](), [aios/syscall/syscall.py:34-46](), [aios/hooks/stores/_global.py:13-18]()

---

# Page: Kernel Architecture

# Kernel Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch.py](runtime/launch.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)

</details>



The AIOS Kernel is implemented as a FastAPI application [runtime/launch.py:45]() that serves as the central orchestration layer for an AI Agent Operating System. It manages the lifecycle of resource managers, handles agent system calls via a standardized REST API, and coordinates request execution through asynchronous schedulers.

## 1. Kernel Overview

The kernel acts as a bridge between the "Natural Language Space" (agent requests) and the "Code Entity Space" (hardware and software resources). It initializes core components, maintains them in a global state, and exposes them through endpoints that simulate OS system calls.

**Key Components in Code:**
- **FastAPI App**: The primary web server instance [runtime/launch.py:45]().
- **active_components**: A global dictionary storing initialized instances of `LLMAdapter`, `StorageManager`, `MemoryManager`, `ToolManager`, and the `Scheduler` [runtime/launch.py:56-62]().
- **SyscallExecutor**: The logic for wrapping requests into syscall objects and routing them to internal queues [runtime/launch.py:69]().

**Kernel Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space (Agent Layer)"
        A1["Agent Request (LLM/Tool/Memory)"]
    end

    subgraph "AIOS Kernel (Abstraction Layer)"
        RE["runtime/launch.py:handle_query()"]
        SE["aios/syscall/syscall.py:SyscallExecutor"]
        AC["runtime/launch.py:active_components"]
    end

    subgraph "Code Entity Space (Resource Managers)"
        LLM["aios/llm_core/adapter.py:LLMAdapter"]
        MEM["aios/memory/manager.py:MemoryManager"]
        STO["aios/storage/storage.py:StorageManager"]
        TOOL["aios/tool/manager.py:ToolManager"]
    end

    A1 -- "POST /query" --> RE
    RE -- "calls" --> SE
    SE -- "dispatches to" --> AC
    AC -- "manages" --> LLM
    AC -- "manages" --> MEM
    AC -- "manages" --> STO
    AC -- "manages" --> TOOL
```
Sources: [runtime/launch.py:45-69](), [runtime/launch.py:660-711]()

## 2. Initialization Sequence

The kernel follows a strict dependency-ordered startup sequence within `initialize_components()` [runtime/launch.py:277-328](). This ensures that managers requiring shared resources (like the Vector DB used by both Memory and Storage) are available when needed.

### 2.1 Component Startup Order

| Step | Component | Function | Description |
| :--- | :--- | :--- | :--- |
| 1 | **LLM Core** | `initialize_llm_cores` [runtime/launch.py:149-174]() | Loads models from config and initializes the `LLMAdapter`. |
| 2 | **Storage** | `initialize_storage_manager` [runtime/launch.py:175-188]() | Mounts the root directory and initializes vector DBs. |
| 3 | **Memory** | `initialize_memory_manager` [runtime/launch.py:189-200]() | Connects to storage and initializes retrieval systems. |
| 4 | **Tools** | `initialize_tool_manager` [runtime/launch.py:201-218]() | Starts the MCP (Model Context Protocol) server. |
| 5 | **Scheduler** | `initialize_scheduler` [runtime/launch.py:219-259]() | Spawns background threads for FIFO or Round Robin processing. |
| 6 | **Factory** | `initialize_agent_factory` [runtime/launch.py:261-275]() | Prepares the `ThreadPoolExecutor` for agent processes. |

### 2.2 Initialization Data Flow

```mermaid
sequenceDiagram
    participant Main as runtime/launch.py
    participant Config as aios/config/config_manager.py
    participant LLM as aios/llm_core/adapter.py
    participant Tool as aios/tool/manager.py
    participant Sched as aios/scheduler/fifo_scheduler.py

    Main->>Config: load_config()
    Config-->>Main: YAML Config Data
    Main->>LLM: useCore(llm_configs)
    LLM-->>Main: LLMAdapter Instance
    Main->>Tool: useToolManager()
    Note over Tool: Starts MCP Subprocess
    Main->>Sched: scheduler.start()
    Note over Sched: Starts Worker Threads
    Main->>Main: Store in active_components
```
Sources: [runtime/launch.py:277-328](), [aios/config/config_manager.py:50-62]()

## 3. The /core/refresh Mechanism

The kernel supports a "hot-reload" feature via the `/core/refresh` endpoint [runtime/launch.py:403-421](). This allows administrators to update the `config.yaml` file and apply changes (such as adding new LLM models or changing scheduler policies) without stopping the FastAPI process.

**Implementation Details:**
1. **Config Reload**: Calls `config.refresh()` to reload the YAML file from disk [aios/config/config_manager.py:103-107]().
2. **Cleanup**: Invokes `cleanup_components()` to stop current scheduler threads and close tool server connections [runtime/launch.py:624-657]().
3. **Re-init**: Calls `initialize_components()` to rebuild the resource managers with new settings [runtime/launch.py:330-350]().

Sources: [runtime/launch.py:403-421](), [aios/config/config_manager.py:103-107]()

## 4. Kernel Entry Point

The kernel is launched via the `launch_kernel.sh` script [runtime/launch_kernel.sh:1](), which executes the FastAPI application as a module.

**Launch Command:**
```bash
python -m runtime.launch
```

Upon execution, the module-level code in `launch.py` triggers the initialization of the `active_components` [runtime/launch.py:327](), and `uvicorn` begins serving requests. For local development, it typically binds to `localhost:8000`.

## 5. System Call Dispatching

When an agent submits a query to `/query`, the kernel uses `handle_query()` [runtime/launch.py:660-711]() to translate the HTTP request into a resource-specific syscall.

**Syscall Execution Logic:**
1. **Validation**: The `QueryRequest` Pydantic model validates the `query_type` (llm, tool, storage, or memory) [runtime/launch.py:118-147]().
2. **Execution**: The `syscall_executor.execute_request()` function is called [runtime/launch.py:706]().
3. **Queuing**: The request is added to a global queue (e.g., `global_llm_req_queue`) [aios/syscall/syscall.py:110-119]().
4. **Wait**: The HTTP handler asynchronously waits for the scheduler to process the request and set the response.

**Code Entity Mapping: Request to Queue**

```mermaid
graph LR
    subgraph "FastAPI Route"
        HQ["runtime/launch.py:handle_query()"]
    end

    subgraph "Syscall Logic"
        SE["aios/syscall/syscall.py:SyscallExecutor"]
        SW["aios/syscall/syscall.py:SysCallWrapper"]
    end

    subgraph "Global Queues"
        LQ["global_llm_req_queue"]
        TQ["global_tool_req_queue"]
        MQ["global_memory_req_queue"]
    end

    HQ -- "calls" --> SE
    SE -- "wraps in" --> SW
    SW -- "pushes to" --> LQ
    SW -- "pushes to" --> TQ
    SW -- "pushes to" --> MQ
```
Sources: [runtime/launch.py:660-711](), [aios/syscall/syscall.py:110-119]()

## 6. Resource Management Integration

The kernel's `active_components` dictionary acts as the registry for all resource-specific managers:

- **LLM Core**: Managed via `LLMAdapter`, supporting multiple backends like `HfLocalBackend` [aios/llm_core/local.py:8]() and `VLLMLocalBackend` [aios/llm_core/local.py:123]().
- **Storage**: Initialized with a `root_dir` and optional vector DB configuration [runtime/launch.py:92-95]().
- **Tool Manager**: Handles the lifecycle of external tools and MCP servers [runtime/launch.py:201-218]().

Sources: [runtime/launch.py:56-62](), [aios/llm_core/local.py:8](), [aios/llm_core/local.py:123]()

---

# Page: System Call Mechanism

# System Call Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/scheduler.py](aios/hooks/modules/scheduler.py)
- [aios/hooks/stores/queue.py](aios/hooks/stores/queue.py)
- [aios/hooks/types/llm.py](aios/hooks/types/llm.py)
- [aios/scheduler/base.py](aios/scheduler/base.py)
- [aios/syscall/__init__.py](aios/syscall/__init__.py)
- [aios/syscall/syscall.py](aios/syscall/syscall.py)

</details>



This page explains how AIOS agents submit resource requests to the kernel — the syscall pathway from HTTP endpoint to queue to scheduler dispatch and back. It covers `SyscallExecutor`, the `POST /query` endpoint, the four syscall types, and the full request lifecycle.

For the scheduler threads that consume these queues, see [Scheduler](#2.3). For the queue data structures themselves, see [Request Queues](#2.4). For the full list of kernel API endpoints, see [API Endpoints](#2.5).

---

## Overview

AIOS uses a syscall model inspired by traditional operating systems. An agent running in userspace cannot directly access LLMs, memory, storage, or tools; instead, it sends typed query objects over HTTP to the kernel's `POST /query` endpoint. The kernel wraps each query in a syscall object, enqueues it to the appropriate resource queue, and blocks until the scheduler processes it and delivers a response.

The central component is `SyscallExecutor`, which manages the instantiation, queuing, and timing metrics of these calls.

Sources: [aios/syscall/syscall.py:34-46](), [aios/syscall/__init__.py:6-24]()

---

## HTTP Entry Point: `POST /query`

Agents submit all resource requests to a single endpoint. The request body carries the agent name, the resource type, and the payload.

**`QueryRequest` model** — [runtime/launch.py:116-145]():

| Field | Type | Description |
|---|---|---|
| `agent_name` | `str` | Identifier of the submitting agent |
| `query_type` | `"llm" \| "tool" \| "storage" \| "memory"` | Selects the resource subsystem |
| `query_data` | `LLMQuery \| ToolQuery \| StorageQuery \| MemoryQuery` | Subsystem-specific payload |

The handler at `runtime/launch.py` calls the global `execute_request` function — which is `SyscallExecutor.execute_request` bound at startup.

Sources: [aios/syscall/syscall.py:632-640](), [aios/hooks/modules/syscall.py:22-68]()

---

## `SyscallExecutor`

`SyscallExecutor` is the engine that transforms natural language or programmatic requests into kernel-managed threads. It is initialized as a singleton within the kernel environment.

- **Class**: `SyscallExecutor` [aios/syscall/syscall.py:34]()
- **Thread Safety**: Uses `threading.Lock()` to manage a global `id` counter for assigning Process IDs (`pid`) to each syscall [aios/syscall/syscall.py:50-51]().
- **Creation**: The `create_syscall` method maps incoming `cerebrum` API queries to kernel-level `Syscall` objects [aios/syscall/syscall.py:55-67]().

Sources: [aios/syscall/syscall.py:34-67]()

---

## The Four Syscall Types

Each resource has a dedicated wrapper class inheriting from the base `Syscall` thread [aios/syscall/__init__.py:6]().

| Class | Query Type | Global Queue Function |
|---|---|---|
| `LLMSyscall` | `LLMQuery` | `global_llm_req_queue_add_message` |
| `StorageSyscall` | `StorageQuery` | `global_storage_req_queue_add_message` |
| `MemorySyscall` | `MemoryQuery` | `global_memory_req_queue_add_message` |
| `ToolSyscall` | `ToolQuery` | `global_tool_req_queue_add_message` |

The factory method `create_syscall` performs the type dispatch:

```python
def create_syscall(self, agent_name: str, query) -> Dict[str, Any]:
    from aios.syscall.memory import MemorySyscall
    if isinstance(query, LLMQuery):
        return LLMSyscall(agent_name, query)
    elif isinstance(query, StorageQuery):
        return StorageSyscall(agent_name, query)
    elif isinstance(query, MemoryQuery):
        return MemorySyscall(agent_name, query)
    elif isinstance(query, ToolQuery):
        return ToolSyscall(agent_name, query)
```

Sources: [aios/syscall/syscall.py:55-67](), [aios/syscall/syscall.py:8-11]()

---

## Syscall Lifecycle: `_execute_syscall`

The internal method `_execute_syscall` drives the full lifecycle of a single resource request. It runs a `while True` loop to support retries for interrupted syscalls (relevant to the Round Robin scheduler's time-slicing).

**Lifecycle Diagram: `_execute_syscall`**

```mermaid
sequenceDiagram
    participant "Agent / POST /query" as A
    participant "SyscallExecutor" as SE
    participant "Global Queue" as Q
    participant "Scheduler Thread" as S
    participant "Resource Manager" as RM

    A->>SE: "_execute_syscall(agent_name, query)"
    loop "while status != done"
        SE->>SE: "create_syscall(agent_name, query)"
        SE->>SE: "syscall.set_status(\"active\")"
        SE->>SE: "assign pid (id_lock counter)"
        SE->>Q: "global_*_req_queue_add_message(syscall)"
        SE->>SE: "syscall.start() + syscall.join()"
        Note over SE: "blocks here until scheduler sets event"
        S->>Q: "get_message(q)"
        S->>RM: "address_request(syscall)"
        RM-->>S: "response"
        S->>S: "syscall.set_response(response)"
        S->>S: "syscall.set_status(\"done\")"
        S->>S: "syscall.event.set()"
        SE->>SE: "syscall.get_response()"
    end
    SE-->>A: "Return response + timing metrics"
```

Sources: [aios/syscall/syscall.py:69-159](), [aios/syscall/__init__.py:26-50]()

**Timing metrics** collected in each iteration:

| Metric | Calculation |
|---|---|
| `waiting_time` | `start_time - created_time` |
| `turnaround_time` | `end_time - created_time` |

Sources: [aios/syscall/syscall.py:143-151]()

---

## `execute_request` Dispatch Logic

`execute_request` is the public entry point. It inspects the query type and routes to the appropriate method. For some query types, it performs multi-step composite operations.

**Dispatch Diagram**

```mermaid
flowchart TD
    A["execute_request(agent_name, query)"]
    A --> B{"Query Type?"}

    B -->|"LLMQuery"| C["execute_llm_syscall()"]
    B -->|"ToolQuery"| D["execute_tool_syscall()"]
    B -->|"MemoryQuery"| E["execute_memory_syscall()"]
    B -->|"StorageQuery"| F["execute_storage_syscall()"]

    subgraph "Internal Processing"
        C1["action_type == 'call_tool'"] --> C2["LLM Call -> Tool Call Chain"]
        E1["operation_type == 'add_agentic_memory'"] --> E2["Analyze -> Retrieve -> Evolve -> Store"]
    end

    C --> C1
    E --> E1
```

Sources: [aios/syscall/syscall.py:632-702]()

---

## Composite Operations

Some `action_type` values trigger multi-step chains that internally invoke multiple syscalls.

### `action_type = "call_tool"` (LLMQuery)
1. Calls `execute_llm_syscall` to determine which tools to invoke [aios/syscall/syscall.py:655]().
2. Extracts `tool_calls` from the `LLMResponse` [aios/syscall/syscall.py:657]().
3. Wraps them in a `ToolQuery` and calls `execute_tool_syscall` [aios/syscall/syscall.py:660]().

### `operation_type = "add_agentic_memory"` (MemoryQuery)
1. `execute_memory_content_analyze`: Uses LLM to extract keywords/tags [aios/syscall/syscall.py:674]().
2. `retrieve_memory_raw`: Finds similar existing memories [aios/syscall/syscall.py:679]().
3. `execute_memory_evolve`: Uses LLM to decide if the new memory should be merged or updated [aios/syscall/syscall.py:683]().
4. Issues final `update_memory` or `add_memory` syscalls [aios/syscall/syscall.py:685-688]().

Sources: [aios/syscall/syscall.py:655-690]()

---

## Code Entity Map

**Diagram: Key Classes and Their Locations**

```mermaid
graph LR
    subgraph "Kernel Entry"
        HQ["handle_query()\nruntime/launch.py"]
        ER["execute_request()\naios/syscall/syscall.py"]
    end

    subgraph "Syscall Logic"
        SE["SyscallExecutor\naios/syscall/syscall.py"]
        BS["Syscall (Base)\naios/syscall/__init__.py"]
    end

    subgraph "Queuing (aios/hooks/stores/_global.py)"
        GLL["global_llm_req_queue_add_message"]
        GST["global_storage_req_queue_add_message"]
        GMM["global_memory_req_queue_add_message"]
        GTL["global_tool_req_queue_add_message"]
    end

    subgraph "Schedulers"
        FIFO["FIFOScheduler\naios/scheduler/fifo_scheduler.py"]
        RR["RRScheduler\naios/scheduler/rr_scheduler.py"]
    end

    HQ --> ER
    ER --> SE
    SE --> BS
    SE --> GLL
    SE --> GST
    SE --> GMM
    SE --> GTL
    GLL --> FIFO
    GLL --> RR
```

Sources: [aios/syscall/syscall.py:1-50](), [aios/syscall/__init__.py:1-40](), [aios/hooks/stores/_global.py:13-18](), [aios/scheduler/base.py:16-49]()

---

# Page: Scheduler

# Scheduler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/types/scheduler.py](aios/hooks/types/scheduler.py)
- [aios/hooks/types/storage.py](aios/hooks/types/storage.py)
- [aios/hooks/types/tool.py](aios/hooks/types/tool.py)
- [aios/scheduler/fifo_scheduler.py](aios/scheduler/fifo_scheduler.py)
- [aios/scheduler/rr_scheduler.py](aios/scheduler/rr_scheduler.py)
- [docs/assets/scheduling-figs/intro.png](docs/assets/scheduling-figs/intro.png)

</details>



The Scheduler is the core component responsible for coordinating the execution of system calls (syscalls) from multiple agents. It retrieves syscalls from global request queues, dispatches them to the appropriate resource managers (LLM, Memory, Storage, Tool), and manages their lifecycle including status tracking and response handling. AIOS provides two scheduler implementations: FIFO (First-In-First-Out) for batched processing and Round Robin (RR) for time-sliced execution with context management.

---

## Architecture Overview

The scheduler sits between the global request queues and resource managers, acting as the orchestrator for all resource access in AIOS.

```mermaid
graph TB
    subgraph "Request Queues"
        LLMQueue["global_llm_req_queue<br/>Queue"]
        MemoryQueue["global_memory_req_queue<br/>Queue"]
        StorageQueue["global_storage_req_queue<br/>Queue"]
        ToolQueue["global_tool_req_queue<br/>Queue"]
    end
    
    subgraph "Scheduler Layer"
        Scheduler["FIFOScheduler or RRScheduler<br/>BaseScheduler"]
        LLMThread["process_llm_requests()<br/>Thread"]
        MemoryThread["process_memory_requests()<br/>Thread"]
        StorageThread["process_storage_requests()<br/>Thread"]
        ToolThread["process_tool_requests()<br/>Thread"]
    end
    
    subgraph "Resource Managers"
        LLMAdapter["LLMAdapter<br/>execute_llm_syscalls()"]
        MemoryMgr["MemoryManager<br/>address_request()"]
        StorageMgr["StorageManager<br/>address_request()"]
        ToolMgr["ToolManager<br/>address_request()"]
    end
    
    LLMQueue -->|"get_llm_syscall()"| LLMThread
    MemoryQueue -->|"get_memory_syscall()"| MemoryThread
    StorageQueue -->|"get_storage_syscall()"| StorageThread
    ToolQueue -->|"get_tool_syscall()"| ToolThread
    
    Scheduler --> LLMThread
    Scheduler --> MemoryThread
    Scheduler --> StorageThread
    Scheduler --> ToolThread
    
    LLMThread -->|"Batch of syscalls"| LLMAdapter
    MemoryThread -->|"Single syscall"| MemoryMgr
    StorageThread -->|"Single syscall"| StorageMgr
    ToolThread -->|"Single syscall"| ToolMgr
```

**Scheduler Architecture**: The scheduler runs parallel processing threads for each resource type. Each thread continuously polls its respective queue and dispatches syscalls to the appropriate manager. LLM requests are typically batched, while other requests are processed individually.

Sources: [aios/scheduler/fifo_scheduler.py:33-98](), [aios/scheduler/rr_scheduler.py:32-59]()

---

## Scheduler Implementations

### FIFO Scheduler

The `FIFOScheduler` processes syscalls in the order they arrive. LLM requests are batched based on a time interval to maximize throughput.

**Key Characteristics:**
- **Batching Interval**: LLM requests are collected for a configurable time interval (default 1.0 seconds) before batch execution [aios/scheduler/fifo_scheduler.py:70-71]().
- **Ordered Processing**: Syscalls are processed strictly in arrival order within their respective resource queues.
- **Implementation**: Inherits from `BaseScheduler` and implements specific processing loops for each resource.

**Implementation Details:**

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `FIFOScheduler` | [aios/scheduler/fifo_scheduler.py:33]() | Main class for FIFO scheduling |
| `process_llm_requests()` | [aios/scheduler/fifo_scheduler.py:206]() | Collects and batches LLM syscalls |
| `_execute_batch_syscalls()` | [aios/scheduler/fifo_scheduler.py:155]() | Executes a list of syscalls via the resource manager |
| `_execute_syscall()` | [aios/scheduler/fifo_scheduler.py:100]() | Executes individual non-LLM syscalls |

Sources: [aios/scheduler/fifo_scheduler.py:33-204]()

### Round Robin Scheduler

The `RRScheduler` implements time-sliced execution, allowing tasks to be interrupted and resumed. This is particularly relevant for LLM tasks when context management is enabled.

**Key Characteristics:**
- **Time Slicing**: Each task is allocated a fixed `time_slice` (default 1.0 seconds) [aios/scheduler/rr_scheduler.py:48-58]().
- **Fairness**: Ensures no single agent monopolizes the LLM core by cycling through active requests.
- **Context Management**: Uses `SimpleContextManager` to save and restore execution states [aios/scheduler/rr_scheduler.py:59]().

```mermaid
sequenceDiagram
    participant Queue as "LLMRequestQueue"
    participant RR as "RRScheduler"
    participant CM as "SimpleContextManager"
    participant LLM as "LLMAdapter"
    
    RR->>Queue: "get_llm_syscall()"
    Queue-->>RR: "LLMSyscall"
    RR->>RR: "set_time_limit(time_slice)"
    RR->>LLM: "execute_llm_syscalls([syscall])"
    LLM->>CM: "generate_response_with_interruption()"
    Note over CM: "Monitors time_limit"
    alt Time Exceeded
        CM->>CM: "save_context(pid)"
        CM-->>RR: "finished=False"
        RR->>Queue: "Re-queue syscall"
    else Completed
        CM-->>RR: "finished=True"
        RR->>RR: "set_status('done')"
    end
```

Sources: [aios/scheduler/rr_scheduler.py:32-183]()

---

## Request Processing Pipeline

The scheduler manages the lifecycle of a syscall from the moment it is retrieved from the queue until it is marked as done.

### Syscall Execution Wrapper

Both schedulers utilize `_execute_syscall` to wrap resource manager calls with status tracking and timing.

1.  **Status Update**: Sets syscall status to `"executing"` [aios/scheduler/fifo_scheduler.py:127]().
2.  **Timing**: Records the start time via `time.time()` [aios/scheduler/fifo_scheduler.py:132]().
3.  **Dispatch**: Calls the provided `executor` function (e.g., `memory_manager.address_request`) [aios/scheduler/fifo_scheduler.py:134]().
4.  **Response Handling**: Sets the response on the syscall object and triggers the `threading.Event` to notify the waiting agent [aios/scheduler/fifo_scheduler.py:135-137]().
5.  **Completion**: Sets status to `"done"` and records end time [aios/scheduler/fifo_scheduler.py:138-139]().

Sources: [aios/scheduler/fifo_scheduler.py:100-153](), [aios/scheduler/rr_scheduler.py:61-113]()

### Batch Execution (LLM)

For LLM requests, the scheduler uses `_execute_batch_syscalls`. It prepares the batch by setting statuses for all included syscalls before invoking the LLM core's batch execution method [aios/scheduler/fifo_scheduler.py:155-194]().

---

## Queue Polling

The scheduler runs dedicated threads that poll the global request queues defined in the syscall types.

| Resource | Queue Getter Function | Manager Method |
|----------|-----------------------|----------------|
| LLM | `get_llm_syscall` | `llm.execute_llm_syscalls` |
| Memory | `get_memory_syscall` | `memory_manager.address_request` |
| Storage | `get_storage_syscall` | `storage_manager.address_request` |
| Tool | `get_tool_syscall` | `tool_manager.address_request` |

**Polling Implementation (FIFO Example):**
```python
def process_memory_requests(self) -> None:
    while self.active:
        try:
            memory_syscall = self.get_memory_syscall()
            self._execute_syscall(
                memory_syscall,
                self.memory_manager.address_request,
                "Memory"
            )
        except Empty:
            pass
```
Sources: [aios/scheduler/fifo_scheduler.py:237-251](), [aios/hooks/types/scheduler.py:14-27]()

---

## Concurrency and Threading

The scheduler is designed to handle concurrent agent requests by leveraging Python's `threading` and `queue` modules.

-   **Daemon Threads**: Processing loops run in daemon threads to allow the kernel to exit cleanly [aios/scheduler/base.py]().
-   **Thread Safety**: Communication between the FastAPI process (SyscallExecutor) and the Scheduler is handled via thread-safe `queue.Queue` objects [aios/hooks/types/tool.py:5](), [aios/hooks/types/storage.py:5]().
-   **Event Signaling**: Each syscall contains a `threading.Event` named `event`. The scheduler calls `syscall.event.set()` after execution, allowing the agent thread (blocked on `event.wait()`) to resume and retrieve the response [aios/scheduler/fifo_scheduler.py:137]().

Sources: [aios/scheduler/fifo_scheduler.py:137-145](), [aios/hooks/types/storage.py:1-10]()

---

# Page: Request Queues

# Request Queues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/__init__.py](aios/hooks/__init__.py)
- [aios/hooks/modules/memory.py](aios/hooks/modules/memory.py)
- [aios/hooks/modules/scheduler.py](aios/hooks/modules/scheduler.py)
- [aios/hooks/stores/__init__.py](aios/hooks/stores/__init__.py)
- [aios/hooks/stores/queue.py](aios/hooks/stores/queue.py)
- [aios/hooks/types/llm.py](aios/hooks/types/llm.py)
- [aios/hooks/types/memory.py](aios/hooks/types/memory.py)
- [aios/hooks/types/scheduler.py](aios/hooks/types/scheduler.py)
- [aios/hooks/types/storage.py](aios/hooks/types/storage.py)
- [aios/hooks/types/tool.py](aios/hooks/types/tool.py)
- [aios/memory/providers/__init__.py](aios/memory/providers/__init__.py)
- [aios/memory/providers/factory.py](aios/memory/providers/factory.py)

</details>



## Purpose and Scope

This document explains the request queue system in AIOS, which serves as the communication backbone between different system components. Request queues manage and buffer requests to various resources, ensuring orderly processing and preventing system overload. These queues are fundamental to the AIOS kernel's operation, particularly in how they interact with the Scheduler component.

## Queue Architecture Overview

AIOS implements four main types of request queues, each dedicated to a specific resource type:

Title: Request Flow Architecture
```mermaid
graph TD
    subgraph "Resource-Specific Queues"
        LLMQueue["LLMRequestQueue"]
        MemQueue["MemoryRequestQueue"]
        StorageQueue["StorageRequestQueue"]
        ToolQueue["ToolRequestQueue"]
    end
    
    subgraph "Scheduler"
        Scheduler["Scheduler Component"]
        FIFO["FIFOScheduler"]
        RR["RRScheduler"]
    end
    
    Agent["Agent"] --> |"Submit requests"| RequestSystem["SyscallExecutor"]
    RequestSystem --> |"Queue requests"| ResourceQueues["Resource-Specific Queues"]
    
    LLMQueue --> |"get_llm_syscall"| Scheduler
    MemQueue --> |"get_memory_syscall"| Scheduler
    StorageQueue --> |"get_storage_syscall"| Scheduler
    ToolQueue --> |"get_tool_syscall"| Scheduler
    
    Scheduler --> |"Process requests"| ResourceManagers["Resource Managers"]
    ResourceManagers --> |"Return results"| Agent
```

Sources:
- [aios/hooks/types/llm.py:1-10]()
- [aios/hooks/types/memory.py:1-10]()
- [aios/hooks/types/storage.py:1-10]()
- [aios/hooks/types/tool.py:1-10]()
- [aios/hooks/modules/scheduler.py:15-25]()

## Queue Types and Implementation

### Queue Data Structure

All request queues are `TypeAlias` definitions backed by Python's standard `Queue` class from the `queue` module. The underlying `Queue` provides thread-safe blocking/non-blocking `get`, `put`, and `empty` operations.

Title: Queue Type Aliases
```mermaid
graph LR
    Q["queue.Queue"]
    LLMRequestQueue["LLMRequestQueue\n(TypeAlias = Queue)"]
    MemoryRequestQueue["MemoryRequestQueue\n(TypeAlias = Queue)"]
    StorageRequestQueue["StorageRequestQueue\n(TypeAlias = Queue)"]
    ToolRequestQueue["ToolRequestQueue\n(TypeAlias = Queue)"]

    Q -- "TypeAlias" --> LLMRequestQueue
    Q -- "TypeAlias" --> MemoryRequestQueue
    Q -- "TypeAlias" --> StorageRequestQueue
    Q -- "TypeAlias" --> ToolRequestQueue
```

Sources:
- [aios/hooks/types/llm.py:3-5]()
- [aios/hooks/types/memory.py:3-5]()
- [aios/hooks/types/storage.py:3-5]()
- [aios/hooks/types/tool.py:3-5]()
- [aios/hooks/stores/queue.py:1-4]()

### Queue Operation Interfaces

Each resource type has its own queue definition and associated function type aliases for interacting with the queue:

| Queue Type | Queue Object | Get Message Alias | Add Message Alias | Check Empty Alias |
|------------|--------------|-------------|-------------|-------------|
| LLM | `LLMRequestQueue` | `LLMRequestQueueGetMessage` | `LLMRequestQueueAddMessage` | `LLMRequestQueueCheckEmpty` |
| Memory | `MemoryRequestQueue` | `MemoryRequestQueueGetMessage` | `MemoryRequestQueueAddMessage` | `MemoryRequestQueueCheckEmpty` |
| Storage | `StorageRequestQueue` | `StorageRequestQueueGetMessage` | `StorageRequestQueueAddMessage` | `StorageRequestQueueCheckEmpty` |
| Tool | `ToolRequestQueue` | `ToolRequestQueueGetMessage` | `ToolRequestQueueAddMessage` | `ToolRequestQueueCheckEmpty` |

Sources:
- [aios/hooks/types/llm.py:5-10]()
- [aios/hooks/types/memory.py:5-10]()
- [aios/hooks/types/storage.py:5-10]()
- [aios/hooks/types/tool.py:5-10]()

### Queue Operations

All queue interactions are routed through helper functions defined in `aios/hooks/stores/queue.py`. These functions wrap the standard `queue.Queue` methods to provide a consistent interface for the AIOS kernel.

| Function | Underlying `Queue` call | Behavior |
|---|---|---|
| `getMessage(q)` | `q.get(block=True, timeout=0.1)` | Blocks for up to 100 ms; raises `Empty` on timeout. |
| `addMessage(q, message)` | `q.put(message)` | Thread-safe enqueueing of a syscall request. |
| `isEmpty(q)` | `q.empty()` | Returns `True` if queue has no pending items. |

The `block=True, timeout=0.1` strategy in `getMessage` is the key mechanism that lets the scheduler poll without spinning at 100% CPU while still remaining responsive to new agent requests.

Sources:
- [aios/hooks/stores/queue.py:7-18]()

## Global Queue Store

### `REQUEST_QUEUE` Registry

The `aios/hooks/stores/queue.py` file maintains a central registry of all active queues in the system:

```python
REQUEST_QUEUE: dict[str, Queue] = {}
```

This dictionary maps resource type keys (e.g., `"memory"`) to their specific `Queue` instances. For example, `useMemoryRequestQueue()` initializes a queue and registers it under the `"memory"` key.

Sources:
- [aios/hooks/stores/queue.py:3]()
- [aios/hooks/modules/memory.py:28-32]()

### Global Accessors and Scheduler Integration

The scheduler relies on `get_*_syscall` callbacks to fetch work. If these are not provided during initialization, the system falls back to global accessor functions usually found in `aios.hooks.stores._global`.

Title: Global Accessor Injection
```mermaid
graph TD
    subgraph "aios/hooks/stores/_global.py"
        LLMGet["global_llm_req_queue_get_message"]
        MemGet["global_memory_req_queue_get_message"]
        StoGet["global_storage_req_queue_get_message"]
        ToolGet["global_tool_req_queue_get_message"]
    end

    subgraph "aios/hooks/modules/scheduler.py"
        useFIFOScheduler["useFIFOScheduler()"]
        fifo_nonblock["fifo_scheduler_nonblock()"]
        rr_nonblock["rr_scheduler_nonblock()"]
    end

    LLMGet -- "params.get_llm_syscall" --> useFIFOScheduler
    MemGet -- "params.get_memory_syscall" --> useFIFOScheduler
    StoGet -- "params.get_storage_syscall" --> useFIFOScheduler
    ToolGet -- "params.get_tool_syscall" --> useFIFOScheduler
```

Sources:
- [aios/hooks/modules/scheduler.py:39-54]()
- [aios/hooks/modules/scheduler.py:131-145]()
- [aios/hooks/modules/scheduler.py:171-186]()
- [aios/hooks/types/scheduler.py:24-27]()

## Request Flow Through Queues

The flow of requests through AIOS queues follows a specific pattern where the `SyscallExecutor` acts as the producer and the `Scheduler` acts as the consumer.

Title: Request Lifecycle
```mermaid
sequenceDiagram
    participant Agent as "Agent Process"
    participant Syscall as "SyscallExecutor"
    participant Queue as "Resource Queue"
    participant Scheduler as "Scheduler (FIFO/RR)"
    participant Manager as "Resource Manager"
    
    Agent->>Syscall: POST /query (Syscall)
    Syscall->>Queue: addMessage(q, message)
    Note over Queue: Thread-safe storage
    Scheduler->>Queue: getMessage(q)
    Queue-->>Scheduler: Return request (or timeout)
    Scheduler->>Manager: address_request(request)
    Manager-->>Scheduler: Response
    Scheduler-->>Agent: Return syscall result
```

Sources:
- [aios/hooks/modules/scheduler.py:67-77]()
- [aios/hooks/stores/queue.py:7-18]()
- [aios/hooks/modules/memory.py:35-46]()

## Scheduler Creation Patterns

The `aios/hooks/modules/scheduler.py` module provides multiple ways to instantiate schedulers and wire them to these queues:

| Function | Scheduler type | Start behavior | Queue wiring |
|---|---|---|---|
| `useFIFOScheduler(params)` | `FIFOScheduler` | Returns `(startScheduler, stopScheduler)` | Uses global `get_*_syscall` accessors if params are None |
| `fifo_scheduler(params)` | `FIFOScheduler` | Context manager (starts/stops automatically) | Directly assigns `LLMRequestQueue` etc. to params |
| `fifo_scheduler_nonblock(params)` | `FIFOScheduler` | Returns instance immediately | Uses global `get_*_syscall` accessors |
| `rr_scheduler_nonblock(params)` | `RRScheduler` | Returns instance immediately | Uses global `get_*_syscall` accessors |

The `fifo_scheduler` context manager variant is unique because it explicitly assigns the `TypeAlias` (the `Queue` class) to the parameters if they are missing, ensuring the scheduler has a local reference to the queue structures.

Sources:
- [aios/hooks/modules/scheduler.py:29-77]()
- [aios/hooks/modules/scheduler.py:82-121]()
- [aios/hooks/modules/scheduler.py:124-161]()
- [aios/hooks/modules/scheduler.py:164-201]()
- [aios/hooks/modules/scheduler.py:105-115]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/storage.py](aios/storage/storage.py)
- [runtime/launch.py](runtime/launch.py)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)
- [scripts/run_litellm.py](scripts/run_litellm.py)
- [tests/modules/agent_load/agent_load_api_test.py](tests/modules/agent_load/agent_load_api_test.py)
- [tests/modules/llm/llm_api_test.py](tests/modules/llm/llm_api_test.py)
- [tests/modules/storage/storage_api_test.py](tests/modules/storage/storage_api_test.py)

</details>



This page documents the FastAPI HTTP endpoints exposed by the AIOS Kernel. These endpoints provide the primary interface for interacting with AIOS from external clients, SDKs, and user interfaces.

For information about the system call mechanism used internally after requests are received, see [System Call Mechanism](2.2). For scheduler implementations that process these requests, see [Scheduler](2.3).

---

## Overview

The AIOS Kernel exposes a RESTful API server via FastAPI on port 8000 (configurable in `config.yaml`). All endpoints are initialized in [runtime/launch.py]() and interact with core components through the `SyscallExecutor` and component managers.

**Server Initialization**

The FastAPI application is created at [runtime/launch.py:45]() with CORS middleware enabled [runtime/launch.py:47-53]() to allow cross-origin requests from web interfaces.

Sources: [runtime/launch.py:45-53]()

---

## API Endpoint Categories

### Endpoint Overview

```mermaid
graph TB
    subgraph "Client Applications"
        WebUI["Web UI"]
        CLI["CLI/Terminal"]
        SDK["AIOS SDK"]
    end
    
    subgraph "FastAPI Server :8000"
        QueryEndpoint["/query<br/>POST"]
        AgentSubmit["/agents/submit<br/>POST"]
        AgentStatus["/agents/{execution_id}/status<br/>GET"]
        AgentPS["/agents/ps<br/>GET"]
        CoreRefresh["/core/refresh<br/>POST"]
        CoreStatus["/core/status<br/>GET"]
        CoreCleanup["/core/cleanup<br/>POST"]
        LLMsList["/core/llms/list<br/>GET"]
        SelectLLMs["/user/select/llms<br/>POST"]
        ConfigUpdate["/core/config/update<br/>POST"]
        ServerStatus["/status<br/>GET"]
    end
    
    subgraph "Request Processing"
        SyscallExecutor["SyscallExecutor"]
        GlobalQueues["Global Request Queues"]
    end
    
    WebUI --> QueryEndpoint
    CLI --> QueryEndpoint
    SDK --> QueryEndpoint
    SDK --> AgentSubmit
    SDK --> AgentStatus
    
    QueryEndpoint --> SyscallExecutor
    AgentSubmit --> AgentFactory["AgentFactory"]
    AgentStatus --> ProcessStore["ProcessStore"]
    
    SyscallExecutor --> GlobalQueues
```

Sources: [runtime/launch.py:45-764]()

---

## Endpoint Reference

### Health and Status Endpoints

| Endpoint | Method | Purpose | Response |
|----------|--------|---------|----------|
| `/status` | GET | Check server health | `{"status": "ok", "message": "..."}` |
| `/core/status` | GET | Get component status | `{"llms": "active", "memory": "active", ...}` |

**GET /status** — `get_server_status()`

Returns the operational status of the AIOS server. Checks the `active_components` dict for any `None` entries and returns `"ok"` if all are populated, or `"warning"` with a list of `inactive_components` if any are missing [runtime/launch.py:352-366]().

**GET /core/status** — `get_status()`

Returns detailed per-component status (`"active"` or `"inactive"`) for each key in `active_components`: `llms`, `memory`, `storage`, `tool`, `scheduler`, `factory` [runtime/launch.py:423-429]().

Sources: [runtime/launch.py:352-366](), [runtime/launch.py:423-429]()

---

### Query Endpoint

**POST /query**

The primary endpoint for executing LLM, memory, storage, and tool operations. This endpoint accepts a `QueryRequest` and routes it to the appropriate manager via the `SyscallExecutor`.

#### Request Model

```mermaid
graph LR
    QueryRequest["QueryRequest"]
    QueryRequest --> agent_name["agent_name: str"]
    QueryRequest --> query_type["query_type: llm|tool|storage|memory"]
    QueryRequest --> query_data["query_data: LLMQuery|ToolQuery|..."]
    
    query_data --> LLMQuery["LLMQuery<br/>- messages<br/>- tools<br/>- action_type<br/>- llms"]
    query_data --> MemoryQuery["MemoryQuery<br/>- operation_type<br/>- params"]
    query_data --> StorageQuery["StorageQuery<br/>- operation_type<br/>- params"]
    query_data --> ToolQuery["ToolQuery<br/>- tool_calls"]
```

#### Query Processing Flow

```mermaid
sequenceDiagram
    participant Client
    participant FastAPI as "FastAPI<br/>/query"
    participant Executor as "SyscallExecutor<br/>execute_request()"
    participant Queue as "Global Queue"
    participant Scheduler
    participant Manager as "Resource Manager"
    
    Client->>FastAPI: POST /query<br/>QueryRequest
    FastAPI->>FastAPI: Validate query_type<br/>Convert query_data
    
    alt query_type == "llm"
        FastAPI->>FastAPI: Check selected_llms<br/>Merge with query.llms
        FastAPI->>Executor: execute_request(agent_name, LLMQuery)
    else query_type == "memory"|"storage"|"tool"
        FastAPI->>Executor: execute_request(agent_name, Query)
    end
    
    Executor->>Executor: create_syscall()<br/>LLMSyscall|MemorySyscall|...
    Executor->>Queue: global_*_req_queue_add_message()
    Executor->>Executor: syscall.join()<br/>Block until complete
    
    Queue->>Scheduler: Scheduler retrieves syscall
    Scheduler->>Manager: execute_*_syscalls()
    Manager-->>Scheduler: Response
    Scheduler->>Executor: syscall.set_response()<br/>syscall.event.set()
    
    Executor-->>FastAPI: result_dict
    FastAPI-->>Client: Response
```

#### Implementation Details

`handle_query()` at [runtime/launch.py:660-711]() branches on `request.query_type`:

- **`"llm"`**: Merges `selected_llms["llms"]` (set via `/user/select/llms`) with any LLMs specified in `request.query_data.llms`, constructs an `LLMQuery`, and dispatches via `asyncio.to_thread(execute_request, ...)` to avoid blocking the event loop [runtime/launch.py:660-681]().
- **`"storage"`**, **`"tool"`**, **`"memory"`**: Constructs the appropriate query type (`StorageQuery`, `ToolQuery`, `MemoryQuery`) and calls `execute_request()` [runtime/launch.py:682-711]().

The `QueryRequest` model uses a Pydantic `@model_validator` to convert the `query_data` dict into the correct typed object (`LLMQuery`, `ToolQuery`, `StorageQuery`, or `MemoryQuery`) based on `query_type` [runtime/launch.py:123-147]().

Sources: [runtime/launch.py:118-147](), [runtime/launch.py:660-711]()

---

### Agent Management Endpoints

These endpoints manage agent lifecycle from submission to result retrieval.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/agents/submit` | POST | Submit agent for execution |
| `/agents/{execution_id}/status` | GET | Get agent execution status |
| `/agents/ps` | GET | List all agent processes |

#### Agent Submission Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/agents/submit"
    participant Factory as "AgentFactory<br/>submitAgent()"
    participant ThreadPool as "ThreadPoolExecutor"
    participant ProcessStore as "ProcessStore<br/>AGENT_PROCESSES"
    participant ProcDir as "proc/{id}.json"
    
    Client->>API: POST AgentSubmit<br/>{agent_id, agent_config}
    API->>Factory: submitAgent(agent_name, task)
    Factory->>ThreadPool: submit(run_agent, ...)
    Factory->>ProcessStore: Store Future by process_id
    Factory-->>API: execution_id
    
    API->>ProcDir: save_agent_process_info()<br/>status: "running"
    API-->>Client: {"execution_id": int, "status": "success"}
    
    Note over ThreadPool: Agent executes asynchronously
    ThreadPool->>ProcessStore: Future.result() available
```

**POST /agents/submit**

Submits an agent for asynchronous execution. Request body:

```json
{
  "agent_id": "agent_name",
  "agent_config": {
    "task": "Task description"
  }
}
```

Implementation at [runtime/launch.py:533-574]():

- Validates agent factory is initialized [runtime/launch.py:538-542]().
- Calls `submitAgent()` from the agent factory [runtime/launch.py:548]().
- Stores process info in `proc/{execution_id}.json` [runtime/launch.py:467-484]().
- Returns `execution_id` for status tracking [runtime/launch.py:570-574]().

**GET /agents/{execution_id}/status** — `get_agent_status()`

Calls `awaitAgentExecution(execution_id)` (stored in `active_components["factory"]["await"]`) [runtime/launch.py:587](). If the underlying `Future` is not yet done, the function returns `None` and the endpoint responds with `{"status": "running"}` [runtime/launch.py:596-599](). If the future is complete, it calls `update_agent_process_status()` to update the `proc/{execution_id}.json` file and returns `{"status": "completed", "result": ...}` [runtime/launch.py:601-605]().

Raises HTTP 404 if `execution_id` is not found in the process store [runtime/launch.py:610-614]().

**GET /agents/ps**

Lists all agent processes and their status by reading JSON files from the `proc/` directory [runtime/launch.py:506-531]().

Sources: [runtime/launch.py:467-531](), [runtime/launch.py:533-622]()

---

### LLM Selection Endpoints

These endpoints manage which LLMs are active for processing queries.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/core/llms/list` | GET | List configured LLMs |
| `/user/select/llms` | POST | Select LLMs for queries |
| `/user/selected/llms` | GET | Get currently selected LLMs |

**POST /user/select/llms**

Allows clients to specify which LLMs should be used for subsequent `/query` requests. The selected LLMs are stored in the `selected_llms` global variable [runtime/launch.py:64-67]():

```python
selected_llms = {
    "llms": []
}
```

Request body:
```json
[
  {"name": "gpt-4o-mini", "backend": "openai"},
  {"name": "qwen3:1.7b", "backend": "ollama"}
]
```

When a `/query` request is received with `query_type="llm"`, the endpoint merges the selected LLMs with any LLMs specified in the query itself [runtime/launch.py:664-675]().

**GET /core/llms/list** — `list_llms()`

Calls `config.get_llms_config().get("models", [])` and returns the list of model configuration objects from `config.yaml` [runtime/launch.py:372-385](). Returns `{"status": "warning", "llms": []}` if the LLM core is not initialized.

Sources: [runtime/launch.py:370-459]()

---

### Configuration Management Endpoints

These endpoints allow runtime configuration updates and component reinitialization.

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/core/refresh` | POST | Reload config and restart components |
| `/core/config/update` | POST | Update API keys and config |
| `/core/cleanup` | POST | Clean up all components |

#### Configuration Refresh Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as "/core/refresh"
    participant ConfigMgr as "ConfigManager<br/>config.refresh()"
    participant Restart as "restart_kernel()"
    participant Init as "initialize_components()"
    
    Client->>API: POST /core/refresh
    API->>ConfigMgr: config.refresh()
    Note over ConfigMgr: Reload config.yaml<br/>and .env
    
    API->>Restart: restart_kernel()
    Restart->>Init: initialize_components()
    
    Init->>Init: initialize_llm_cores()
    Init->>Init: initialize_storage_manager()
    Init->>Init: initialize_memory_manager()
    Init->>Init: initialize_tool_manager()
    Init->>Init: initialize_scheduler()
    Init->>Init: initialize_agent_factory()
    
    Init-->>Restart: Updated active_components
    Restart-->>API: Success
    API-->>Client: {"status": "success"}
```

**POST /core/refresh**

Reloads configuration from `config.yaml` and `.env`, then reinitializes all components without restarting the server [runtime/launch.py:403-421]().

**POST /core/config/update**

Updates configuration values (primarily API keys) and automatically triggers a refresh [runtime/launch.py:713-757]():

Request body:
```json
{
  "name": "gpt-4o-mini",
  "provider": "openai",
  "api_key": "sk-..."
}
```

Implementation:
1. Validates required fields (provider, api_key) [runtime/launch.py:721-726]().
2. Updates `config.config["api_keys"][provider]` [runtime/launch.py:734]().
3. Calls `config.save_config()` to persist changes [runtime/launch.py:741]().
4. Calls `refresh_configuration()` to reinitialize components [runtime/launch.py:743]().
5. Rolls back on failure.

**POST /core/cleanup**

Gracefully shuts down all active components [runtime/launch.py:624-657]():
- Stops scheduler [runtime/launch.py:633]().
- Cleans up tool manager (stops MCP server subprocess) [runtime/launch.py:644-645]().
- Cleans up memory, storage, and LLM components.

Sources: [runtime/launch.py:330-350](), [runtime/launch.py:403-421](), [runtime/launch.py:624-657](), [runtime/launch.py:713-757]()

---

## Request and Response Models

### QueryRequest Model

`QueryRequest` is defined at [runtime/launch.py:118-147](). It uses `Literal["llm", "tool", "storage", "memory"]` for `query_type` and a union type for `query_data`. A `@model_validator(mode='before')` named `convert_query_data` inspects `query_type` and constructs the appropriate typed object from the raw dict using the mapping `{'llm': LLMQuery, 'tool': ToolQuery, 'storage': StorageQuery, 'memory': MemoryQuery}` [runtime/launch.py:123-147]().

### Query Type Models

From the `cerebrum` package:

| Model | Fields | Source |
|-------|--------|--------|
| `LLMQuery` | `messages`, `tools`, `action_type`, `llms`, `temperature`, `max_new_tokens` | `cerebrum.llm.apis` |
| `MemoryQuery` | `operation_type`, `params` | `cerebrum.memory.apis` |
| `StorageQuery` | `operation_type`, `params` | `cerebrum.storage.apis` |
| `ToolQuery` | `tool_calls` | `cerebrum.tool.apis` |

### AgentSubmit Model

`AgentSubmit` is defined at [runtime/launch.py:114-116](). It has two fields: `agent_id` (str) and `agent_config` (Dict[str, Any]). The `agent_config` dict must contain a `"task"` key used as the task input to `submitAgent()`.

Sources: [runtime/launch.py:114-147](), [runtime/launch.py:27-33]()

---

## Error Handling

All endpoints use FastAPI's `HTTPException` for error responses. The `detail` field typically contains a dict with `"error"`, `"message"`, and `"traceback"` keys for 500-level errors, or a plain string for simpler cases.

Common status codes:

| Status Code | Meaning | Example |
|-------------|---------|---------|
| 400 | Bad Request | Component not initialized, invalid parameters |
| 404 | Not Found | Agent execution ID not found |
| 500 | Internal Server Error | Component initialization failure, execution errors |

Error handling examples at [runtime/launch.py:416-421](), [runtime/launch.py:562-574](), [runtime/launch.py:606-622]().

Sources: [runtime/launch.py:416-421](), [runtime/launch.py:562-574](), [runtime/launch.py:606-622](), [runtime/launch.py:710-711]()

---

## Complete Endpoint Summary

### Table of All Endpoints

| Category | Endpoint | Method | Description |
|----------|----------|--------|-------------|
| **Health** | `/status` | GET | Server health check |
| **Query** | `/query` | POST | Execute LLM/memory/storage/tool requests |
| **Agent** | `/agents/submit` | POST | Submit agent for execution |
| **Agent** | `/agents/{execution_id}/status` | GET | Get agent execution status |
| **Agent** | `/agents/ps` | GET | List all agent processes |
| **LLM** | `/core/llms/list` | GET | List configured LLM models |
| **LLM** | `/user/select/llms` | POST | Select LLMs for queries |
| **LLM** | `/user/selected/llms` | GET | Get selected LLMs |
| **Config** | `/core/refresh` | POST | Reload config and restart |
| **Config** | `/core/config/update` | POST | Update API keys and config |
| **Config** | `/core/status` | GET | Get component status |
| **Config** | `/core/cleanup` | POST | Cleanup all components |

Sources: [runtime/launch.py:1-764]()

---

## Server Configuration

The server host and port are configured via the `ConfigManager`. The server is started via `uvicorn.run(app, host=host, port=port)` at [runtime/launch.py:760-764](), reading host and port from `config.get_server_config()`.

CORS middleware at [runtime/launch.py:47-53]() currently allows all origins (`allow_origins=["*"]`) — this should be restricted in production deployments.

Sources: [runtime/launch.py:47-53](), [runtime/launch.py:760-764]()

---

# Page: Resource Management

# Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/llm_core/utils.py](aios/llm_core/utils.py)
- [aios/tool/manager.py](aios/tool/manager.py)
- [runtime/launch.py](runtime/launch.py)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)

</details>



This page provides a parent overview of the four resource management subsystems in the AIOS kernel: **LLM**, **Memory**, **Storage**, and **Tool**. It explains how each manager is initialized, how the scheduler dispatches syscalls to them, and the common `address_request` dispatch pattern shared by three of the four managers.

For details on the scheduler that drives requests into these managers, see [Scheduler](#2.3). For the syscall types and the queue mechanism that feeds them, see [Request Queues](#2.4) and [System Call Mechanism](#2.2). For per-manager deep dives, see [LLM Management](#3.1), [Memory Management](#3.2), [Storage Management](#3.3), and [Tool Management](#3.4).

---

## Overview

The AIOS kernel owns four resource managers. Agents never call managers directly. Instead, agents submit typed syscalls via the kernel's `/query` HTTP endpoint. The scheduler dequeues those syscalls and dispatches them to the appropriate manager.

**Resource Manager Summary**

| Manager | Class | Hook | Syscall Type | Dispatch Method |
|---|---|---|---|---|
| LLM | `LLMAdapter` | `useCore` | `LLMSyscall` | `execute_llm_syscalls(batch)` |
| Memory | `MemoryManager` / `BaseMemoryManager` | `useMemoryManager` | `MemorySyscall` | `address_request(syscall)` |
| Storage | `StorageManager` | `useStorageManager` | `StorageSyscall` | `address_request(syscall)` |
| Tool | `ToolManager` | `useToolManager` | `ToolSyscall` | `address_request(syscall)` |

Sources: [runtime/launch.py:14-18](), [runtime/launch.py:149-218]()

---

## Initialization Order

All four managers are initialized during kernel startup inside `initialize_components()` in `runtime/launch.py`. The order is fixed by dependency: storage must be ready before memory, since the memory manager's retriever backends (ChromaDB or Qdrant) may use storage-adjacent infrastructure.

**Kernel Startup: Component Initialization Sequence**

```mermaid
flowchart TD
    A["initialize_components()"] --> B["initialize_llm_cores()\nuseCore()"]
    A --> C["initialize_storage_manager()\nuseStorageManager()"]
    C --> D["initialize_memory_manager()\nuseMemoryManager()"]
    A --> E["initialize_tool_manager()\nuseToolManager()"]
    B & D & C & E --> F["initialize_scheduler()\nfifo_scheduler / rr_scheduler"]
    F --> G["initialize_agent_factory()\nuseFactory()"]
```

Sources: [runtime/launch.py:277-325]()

---

## The `address_request` Dispatch Pattern

Three of the four managers — `BaseMemoryManager`, `StorageManager`, and `ToolManager` — implement an `address_request(syscall)` method. When the scheduler pulls a syscall from the queue, it calls this method directly. The method inspects `syscall.query.operation_type` (for memory/storage) or `syscall.query.tool_calls` (for tools) and routes to the appropriate internal implementation.

**`address_request` Dispatch Pattern (Memory Example)**

```mermaid
flowchart LR
    Sched["Scheduler\n(FIFOScheduler / RRScheduler)"] -->|"memory_manager.address_request(syscall)"| AM["BaseMemoryManager\n.address_request()"]
    AM -->|"operation_type == add_memory"| AddM["add_memory(memory_note)"]
    AM -->|"operation_type == remove_memory"| RemM["remove_memory(memory_id)"]
    AM -->|"operation_type == update_memory"| UpdM["update_memory(memory_note)"]
    AM -->|"operation_type == get_memory"| GetM["get_memory(memory_id)"]
    AM -->|"operation_type == retrieve_memory"| RetM["retrieve_memory(memory_query)"]
```

Sources: [aios/tool/manager.py:80-115](), [runtime/launch.py:118-147]()

The LLM manager diverges from this pattern. Rather than `address_request`, it exposes `execute_llm_syscalls(batch)`, which accepts a **list** of `LLMSyscall` objects and processes them concurrently using `ThreadPoolExecutor`. This batch interface allows the FIFO scheduler to accumulate LLM requests over a configurable `batch_interval` before dispatching them together.

---

## Data Flow: Agent Request to Manager Response

**End-to-End Syscall Lifecycle**

```mermaid
sequenceDiagram
    participant Agent
    participant KernelHTTP as "POST /query\n(runtime/launch.py)"
    participant Executor as "SyscallExecutor\n(aios/syscall/syscall.py)"
    participant Queue as "Request Queue\n(LLM/Memory/Storage/Tool)"
    participant Sched as "Scheduler\n(FIFOScheduler/RRScheduler)"
    participant Manager as "Resource Manager\n(LLMAdapter/MemoryManager/StorageManager/ToolManager)"

    Agent->>KernelHTTP: POST /query {query_type, query_data}
    KernelHTTP->>Executor: execute_request(agent_name, query)
    Executor->>Queue: add typed Syscall to queue
    Executor->>Executor: syscall.start(); syscall.join()
    Sched->>Queue: dequeue syscall
    Sched->>Manager: address_request(syscall) OR execute_llm_syscalls(batch)
    Manager->>Manager: process and set response
    Manager-->>Sched: return response
    Sched->>Executor: syscall.event.set()
    Executor-->>Agent: return {response, timing metrics}
```

Sources: [runtime/launch.py:118-147](), [runtime/launch.py:69-70]()

---

## LLM Manager

**Hook:** `useCore()` from `aios/hooks/modules/llm`

The LLM core is the kernel's abstraction over all configured LLM backends. At initialization, `initialize_llm_cores` reads the configuration and calls `useCore` to instantiate the necessary backends.

Supported backends include local HuggingFace models, vLLM, SGLang, and various cloud APIs.

| Backend | Launch Script / Config | Notes |
|---|---|---|
| vLLM | `scripts/launch_vllm.sh` | Uses `vllm serve` with tool parser [scripts/launch_vllm.sh:1-5]() |
| SGLang | `scripts/launch_sglang.sh` | Supports `Qwen2.5-VL` with grammar backend [scripts/launch_sglang.sh:1-3]() |
| LiteLLM | Integrated in `LLMAdapter` | Handles multi-provider routing and tool call decoding [aios/llm_core/utils.py:178-209]() |

Sources: [runtime/launch.py:149-174](), [aios/llm_core/utils.py:12-57]()

---

## Memory Manager

**Hook:** `useMemoryManager()` from `aios/hooks/modules/memory`

The memory manager stores and retrieves `MemoryNote` objects. It is initialized via `initialize_memory_manager` which takes a `MemoryConfig` and a reference to the `storage_manager`.

**Memory Operations:**
Agents interact with memory via `MemoryQuery` objects. The system supports semantic retrieval, adding, and updating memories. It utilizes `ContextInjector` and `ConversationExtractor` to maintain agent state and context during execution.

Sources: [runtime/launch.py:189-200](), [runtime/launch.py:24-25](), [runtime/launch.py:29-30]()

---

## Storage Manager

**Hook:** `useStorageManager()` from `aios/hooks/modules/storage`

The storage manager provides file system operations through the Local Semantic File System (LSFS). It is initialized via `initialize_storage_manager` in `runtime/launch.py`.

The storage manager is configured with a `root_dir` and can optionally use a vector database for semantic indexing of file content.

Sources: [runtime/launch.py:175-187](), [runtime/launch.py:92-96]()

---

## Tool Manager

**Class:** `ToolManager` in [aios/tool/manager.py]()  
**Hook:** `useToolManager()` from `aios/hooks/modules/tool`

`ToolManager` handles external tool invocations. On construction, it starts an MCP (Model Context Protocol) server as a background subprocess via `_start_mcp_server()`. The MCP server script path is retrieved via `config.get_mcp_server_script_path()`.

`address_request(syscall)` reads `syscall.query.tool_calls` and for each call:
1. Acquires a per-tool lock (via `tool_conflict_map_lock`) to prevent concurrent invocations of the same tool [aios/tool/manager.py:96-98]().
2. Loads the tool instance using `AutoTool.from_preloaded(tool_org_and_name)` [aios/tool/manager.py:117-119]().
3. Calls `tool.run(params=tool_params)` [aios/tool/manager.py:102]().
4. Returns a `ToolResponse` [aios/tool/manager.py:106-109]().

`cleanup()` terminates the MCP server subprocess [aios/tool/manager.py:75-78]().

Sources: [aios/tool/manager.py:16-119](), [runtime/launch.py:201-218]()

---

## Manager-to-Scheduler Wiring

The scheduler is initialized with references to all initialized components. Both `fifo_scheduler` and `rr_scheduler` are available as hooks.

**Scheduler ↔ Manager Wiring**

```mermaid
flowchart LR
    subgraph "Kernel Components"
        LLM["LLM Core"]
        MEM["Memory Manager"]
        STO["Storage Manager"]
        TOO["Tool Manager"]
    end

    subgraph "Scheduler"
        S["initialize_scheduler()"]
    end

    S --> LLM
    S --> MEM
    S --> STO
    S --> TOO
```

Sources: [runtime/launch.py:219-258](), [runtime/launch.py:19-20]()

---

# Page: LLM Management

# LLM Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/llm_core/utils.py](aios/llm_core/utils.py)
- [aios/tool/manager.py](aios/tool/manager.py)

</details>



This page documents the LLM management subsystem in AIOS, which provides a unified interface for interacting with multiple LLM backends. The `LLMAdapter` class serves as the central abstraction layer that handles backend initialization, request routing, parallel execution, and context management.

For information about how LLM requests are scheduled and queued, see [Scheduler](#2.3). For details on the system call mechanism that routes LLM queries to the adapter, see [System Call Mechanism](#2.2).

## LLM Adapter Architecture

The `LLMAdapter` class in [aios/llm_core/adapter.py:60-911]() is the core component responsible for managing all LLM interactions. It initializes multiple backend configurations, sets up API keys, and provides a unified interface for executing LLM requests.

Title: LLM Adapter Architecture
```mermaid
graph TB
    subgraph "Initialization Flow"
        Init["LLMAdapter.__init__()"]
        SetupKeys["_setup_api_keys()"]
        InitLLMs["_initialize_llms()"]
        InitSingle["_initialize_single_llm()"]
        CreateRouter["Create Router Strategy"]
    end
    
    subgraph "Configuration Sources"
        ConfigYAML["config.yaml<br/>llms.models"]
        EnvVars[".env<br/>API Keys"]
        ConfigMgr["ConfigManager<br/>Singleton"]
    end
    
    subgraph "Initialized State"
        LLMConfigs["self.llm_configs<br/>List[LLMConfig]"]
        LLMs["self.llms<br/>List[Backend Objects]"]
        Router["self.router<br/>SequentialRouting | SmartRouting"]
        ContextMgr["self.context_manager<br/>SimpleContextManager"]
    end
    
    Init --> SetupKeys
    SetupKeys --> InitLLMs
    InitLLMs --> InitSingle
    InitSingle --> CreateRouter
    
    ConfigYAML --> ConfigMgr
    EnvVars --> ConfigMgr
    ConfigMgr --> SetupKeys
    ConfigMgr --> InitLLMs
    
    SetupKeys --> LLMConfigs
    InitLLMs --> LLMs
    CreateRouter --> Router
    Init --> ContextMgr
```

**LLM Adapter Initialization Flow**

The `LLMConfig` dataclass [aios/llm_core/adapter.py:32-59]() defines the configuration structure for each LLM:

| Field | Type | Description |
|-------|------|-------------|
| `name` | `str` | Model identifier (e.g., "gpt-4o-mini") |
| `backend` | `Optional[str]` | Backend type (openai, gemini, ollama, hflocal, vllm, etc.) |
| `max_gpu_memory` | `Optional[str]` | GPU memory allocation for local models |
| `eval_device` | `Optional[str]` | Device for model evaluation (cuda:0, cpu, etc.) |
| `hostname` | `Optional[str]` | API base URL for hosted models |
| `api_key` | `Optional[str]` | Optional API key override |

Sources: [aios/llm_core/adapter.py:60-144](), [aios/llm_core/adapter.py:32-59](), [aios/config/config_manager.py:1-264]()

## Backend Support

AIOS supports multiple LLM backends divided into cloud API providers and local/self-hosted models. For a detailed breakdown of each backend, see [LLM Backends](#3.1.1).

Title: Backend Type Resolution
```mermaid
graph TB
    subgraph "Backend Initialization"
        InitSingle["_initialize_single_llm(config)"]
        CheckBackend{"config.backend"}
    end
    
    subgraph "Cloud APIs (via litellm)"
        OpenAI["openai/<br/>model_name"]
        Gemini["gemini/<br/>model_name"]
        Anthropic["anthropic/<br/>model_name"]
        Groq["groq/<br/>model_name"]
        Novita["novita/<br/>model_name"]
    end
    
    subgraph "Local Backends"
        HF["HfLocalBackend<br/>AutoModelForCausalLM"]
        VLLM["OpenAI Client<br/>base_url=hostname"]
        Ollama["OllamaBackend<br/>via LiteLLM"]
    end
    
    subgraph "API Key Sources"
        ConfigFile["config.yaml<br/>api_keys"]
        EnvVars["Environment<br/>OPENAI_API_KEY<br/>GEMINI_API_KEY<br/>etc."]
    end
    
    InitSingle --> CheckBackend
    
    CheckBackend -->|"hflocal"| HF
    CheckBackend -->|"vllm"| VLLM
    CheckBackend -->|"ollama"| Ollama
    CheckBackend -->|"openai"| OpenAI
    CheckBackend -->|"gemini"| Gemini
    CheckBackend -->|"anthropic"| Anthropic
    CheckBackend -->|"groq"| Groq
    CheckBackend -->|"novita"| Novita
    
    ConfigFile --> InitSingle
    EnvVars --> InitSingle
```

### Cloud API Backends
Cloud backends are handled via `litellm.completion()` [aios/llm_core/adapter.py:245-272](). API keys are set up in `_setup_api_keys()` [aios/llm_core/adapter.py:145-179]() which checks the `ConfigManager` and environment variables.

### Local/Self-Hosted Backends
- **HuggingFace Local (`hflocal`)**: Instantiates `HfLocalBackend` [aios/llm_core/local.py:8-121]() using `transformers`.
- **vLLM**: Creates an OpenAI-compatible client pointing to a local server [aios/llm_core/adapter.py:234-243]().
- **Ollama**: Managed via `OllamaBackend` and the `ollama/` prefix [aios/llm_core/local.py:237-301]().

Sources: [aios/llm_core/adapter.py:211-274](), [aios/llm_core/local.py:8-301]()

## Request Processing Pipeline

The LLM adapter processes requests in two stages: batch collection and parallel execution across grouped backends.

Title: Request Processing Sequence
```mermaid
sequenceDiagram
    participant Sched as Scheduler
    participant Adapter as LLMAdapter
    participant Router as Router Strategy
    participant ThreadPool as ThreadPoolExecutor
    participant Backend as LLM Backend
    
    Sched->>Adapter: execute_llm_syscalls(batch)
    
    Note over Adapter: 1. Validate syscalls
    Adapter->>Adapter: Check selected LLM availability
    
    Note over Adapter: 2. Route requests
    Adapter->>Router: get_model_idxs(selected_llms, queries)
    Router-->>Adapter: [model_idx, ...]
    
    Note over Adapter: 3. Group by model
    Adapter->>Adapter: Group syscalls by model_idx
    
    Note over Adapter: 4. Parallel execution
    loop For each model group
        Adapter->>ThreadPool: submit(_process_batch_for_model)
        ThreadPool->>ThreadPool: Inner parallel execution
        loop For each syscall in group
            ThreadPool->>Backend: execute_llm_syscall(model_idx, syscall)
            Backend-->>ThreadPool: (syscall, LLMResponse)
        end
        ThreadPool-->>Adapter: [(idx, (syscall, response)), ...]
    end
    
    Note over Adapter: 5. Update syscalls
    Adapter->>Adapter: Set responses, statuses, event.set()
    Adapter-->>Sched: Return
```

### Batch and Single Request Processing
The `execute_llm_syscalls()` method [aios/llm_core/adapter.py:333-498]() handles batched requests, while `execute_llm_syscall()` [aios/llm_core/adapter.py:552-672]() processes individual requests.

1. **Validation**: Checks if selected LLMs are available using `check_availability_for_selected_llm_lists()` [aios/llm_core/utils.py:378-388]().
2. **Tool Preparation**: Merges messages with tool definitions for models without native support using `merge_messages_with_tools()` [aios/llm_core/utils.py:12-57]().
3. **Response Decoding**: Decodes tool calls from various formats (LiteLLM, HF) using utility functions in [aios/llm_core/utils.py:134-220]().

Sources: [aios/llm_core/adapter.py:333-672](), [aios/llm_core/utils.py:12-388]()

## Routing Strategies

AIOS supports different routing strategies to map agent requests to specific model backends. For details, see [Routing Strategies](#3.1.2).

Title: Routing Strategy Architecture
```mermaid
graph TB
    subgraph "Router Selection"
        Config["config.yaml<br/>llms.router.strategy"]
        CheckStrategy{"strategy value?"}
        SeqRouter["SequentialRouting"]
        SmartRouter["SmartRouting"]
    end
    
    subgraph "Sequential Routing"
        SeqLogic["Round-robin selection<br/>from available models"]
    end
    
    subgraph "Smart Routing"
        SmartInput["Queries + Selected LLMs"]
        QueryStore["QueryStore<br/>ChromaDB/Qdrant"]
        Optimizer["PuLP solver<br/>Linear Programming"]
    end
    
    Config --> CheckStrategy
    CheckStrategy -->|"sequential"| SeqRouter
    CheckStrategy -->|"smart"| SmartRouter
    
    SmartRouter --> SmartInput
    SmartInput --> QueryStore
    QueryStore --> Optimizer
```

- **Sequential Routing**: Implements round-robin selection [aios/llm_core/routing.py:53-121]().
- **Smart Routing**: Optimizes for cost and performance using historical query data and linear programming [aios/llm_core/routing.py:182-419]().

Sources: [aios/llm_core/routing.py:53-419]()

## Context Management

The `SimpleContextManager` enables time-limited LLM generation with interruption and resumption capabilities. For details, see [Context Management for LLMs](#3.1.3).

Title: Context Management Flow
```mermaid
graph TB
    subgraph "Context Manager Flow"
        Start["generate_response_with_interruption()"]
        CheckType{"Model Type?"}
        HFPath["HuggingFace Model"]
        APIPath["String/OpenAI Client"]
    end
    
    subgraph "HuggingFace Generation"
        GenLoop["Token-by-token generation<br/>with time checking"]
        TimeCheck{"time > limit?"}
        SaveCtx["Save context_dict[pid]"]
    end
    
    subgraph "API Generation"
        ProcessStream["process_completion_streaming_response()"]
        StreamTime{"time > limit?"}
        SaveResp["Save partial response"]
    end
    
    Start --> CheckType
    CheckType -->|"hflocal"| HFPath
    CheckType -->|"API/vLLM"| APIPath
    
    HFPath --> GenLoop
    GenLoop --> TimeCheck
    TimeCheck -->|"Exceeded"| SaveCtx
    
    APIPath --> ProcessStream
    ProcessStream --> StreamTime
    StreamTime -->|"Exceeded"| SaveResp
```

The context manager stores state (like `past_key_values` for local models or partial strings for APIs) in `self.context_dict` [aios/context/simple_context.py:50]() indexed by process ID.

Sources: [aios/context/simple_context.py:16-444](), [aios/llm_core/adapter.py:714-736]()

---

# Page: LLM Backends

# LLM Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)

</details>



## Purpose and Scope

This document describes the LLM backend infrastructure in AIOS, covering all supported LLM providers and their configuration. LLM backends are the actual model execution engines that process agent requests. AIOS supports multiple backend types: cloud API services (OpenAI, Gemini, Anthropic, etc.) and local/self-hosted models (HuggingFace, Ollama, vLLM).

For information about how requests are routed between backends, see [Routing Strategies](3.1.2). For context management during LLM generation, see [Context Management for LLMs](3.1.3).

## Backend Architecture Overview

The `LLMAdapter` class [aios/llm_core/adapter.py:60-90]() serves as the unified interface to all backend types. It abstracts away the differences between cloud APIs and local models, providing a consistent interface for the scheduler and agents.

Title: LLM Backend Architecture
```mermaid
graph TB
    subgraph "Configuration Layer"
        ConfigYAML["config.yaml<br/>llms.models[]"]
        EnvVars[".env<br/>API Keys"]
        ConfigMgr["ConfigManager<br/>aios/config/config_manager.py"]
    end
    
    subgraph "Adapter Layer"
        LLMAdapter["LLMAdapter<br/>aios/llm_core/adapter.py"]
        LLMConfig["LLMConfig<br/>aios/llm_core/adapter.py"]
        InitMethod["_initialize_llms()<br/>_initialize_single_llm()"]
    end
    
    subgraph "Cloud Backends via litellm"
        OpenAI["OpenAI API<br/>litellm.completion()"]
        Gemini["Gemini API<br/>litellm.completion()"]
        Anthropic["Anthropic API<br/>litellm.completion()"]
        Groq["Groq API<br/>litellm.completion()"]
    end
    
    subgraph "Local Backends"
        HfLocal["HfLocalBackend<br/>aios/llm_core/local.py"]
        Ollama["OllamaBackend<br/>aios/llm_core/local.py"]
        vLLM["VLLMLocalBackend<br/>aios/llm_core/local.py"]
    end
    
    ConfigYAML --> ConfigMgr
    EnvVars --> ConfigMgr
    ConfigMgr --> LLMAdapter
    LLMAdapter --> InitMethod
    InitMethod --> LLMConfig
    
    LLMAdapter -->|"litellm string"| OpenAI
    LLMAdapter -->|"litellm string"| Gemini
    LLMAdapter -->|"litellm string"| Anthropic
    LLMAdapter -->|"litellm string"| Groq
    
    LLMAdapter -->|"HfLocalBackend instance"| HfLocal
    LLMAdapter -->|"OpenAI client (via adapter)"| Ollama
    LLMAdapter -->|"OpenAI client (via adapter)"| vLLM
```

**Sources:** [aios/llm_core/adapter.py:60-275](), [aios/config/config_manager.py:5-23](), [aios/llm_core/local.py:8-12]()

## Supported Backend Types

### Cloud API Backends

Cloud backends use the `litellm` library to provide a unified interface. The `LLMAdapter` stores these as model identifier strings prefixed with the provider name [aios/llm_core/adapter.py:243-270]().

| Provider | `backend` value | Model String Stored | Required API Key |
|----------|----------------|---------------------|------------------|
| OpenAI | `openai` | `openai/{model-name}` | `OPENAI_API_KEY` |
| Gemini | `gemini` | `gemini/{model-name}` | `GEMINI_API_KEY` |
| Anthropic | `anthropic` | `anthropic/{model-name}` | `ANTHROPIC_API_KEY` |
| Groq | `groq` | `groq/{model-name}` | `GROQ_API_KEY` |
| Novita | `novita` | `novita/{model-name}` | `NOVITA_API_KEY` |

During initialization, `_initialize_single_llm()` [aios/llm_core/adapter.py:209-274]() routes to the correct path based on the `backend` value.

Title: Backend Dispatch Logic in _initialize_single_llm
```mermaid
graph TB
    Start["_initialize_single_llm(config: LLMConfig)"]
    CheckBackend{"config.backend"}
    
    subgraph "HuggingFace Path"
        CreateHF["HfLocalBackend(model_name, max_gpu_memory, eval_device)"]
    end
    
    subgraph "OpenAI-Compatible Path (vllm/sglang)"
        CheckHostname{"config.hostname set?"}
        CreateOAI["OpenAI(base_url=config.hostname)"]
    end
    
    subgraph "LiteLLM Path (openai/gemini/etc)"
        BuildString["Return backend + '/' + config.name"]
    end
    
    Start --> CheckBackend
    CheckBackend -->|"huggingface"| CreateHF
    CheckBackend -->|"vllm"| CheckHostname
    CheckBackend -->|"openai/gemini/..."| BuildString
    
    CheckHostname -->|Yes| CreateOAI
    CreateOAI --> ReturnModel["Return model identifier"]
    CreateHF --> ReturnModel
    BuildString --> ReturnModel
```

**Sources:** [aios/llm_core/adapter.py:209-274](), [aios/llm_core/adapter.py:145-161]()

### Local and Self-Hosted Backends

#### HuggingFace Local Backend (`HfLocalBackend`)

`HfLocalBackend` [aios/llm_core/local.py:8-122]() loads models using `transformers`.

- **Model Loading:** Uses `AutoModelForCausalLM.from_pretrained()` with `device_map="auto"` [aios/llm_core/local.py:38-42]().
- **Tokenization:** Uses `AutoTokenizer` and sets a default chat template [aios/llm_core/local.py:43-47]().
- **Inference:** Supports local `generate()` [aios/llm_core/local.py:68-121]() and remote `inference_online()` [aios/llm_core/local.py:49-66]().

**Sources:** [aios/llm_core/local.py:8-122]()

#### vLLM Local Backend (`VLLMLocalBackend`)

`VLLMLocalBackend` [aios/llm_core/local.py:123-235]() provides an interface for high-throughput inference.

- **Initialization:** Can initialize a local `vllm.LLM` instance [aios/llm_core/local.py:170-173]() or connect to a hosted instance via `hostname`.
- **Note:** In the `LLMAdapter`, `vllm` backends with a `hostname` are initialized as `openai.OpenAI` clients for compatibility [aios/llm_core/adapter.py:232-241]().

**Sources:** [aios/llm_core/local.py:123-235](), [aios/llm_core/adapter.py:232-241]()

#### Ollama Backend (`OllamaBackend`)

`OllamaBackend` [aios/llm_core/local.py:237-302]() handles requests to local Ollama servers.

- **Protocol:** Uses the OpenAI-compatible endpoint of Ollama if a `hostname` is provided [aios/llm_core/local.py:257-261]().
- **Fallback:** The `LLMAdapter` often treats `ollama` as a LiteLLM provider [aios/llm_core/adapter.py:243-270]().

**Sources:** [aios/llm_core/local.py:237-302](), [aios/llm_core/adapter.py:243-270]()

## Backend Initialization Process

Title: LLMAdapter Initialization Sequence
```mermaid
sequenceDiagram
    participant CM as ConfigManager
    participant LA as LLMAdapter
    participant SAK as _setup_api_keys()
    participant ILLM as _initialize_llms()
    participant ISLLM as _initialize_single_llm()

    LA->>SAK: Initialize API keys
    SAK->>CM: get_api_key(provider)
    CM-->>SAK: return key
    SAK->>SAK: Set os.environ[ENV_VAR]

    LA->>ILLM: Start loop over configs
    loop for each config
        ILLM->>ISLLM: _initialize_single_llm(config)
        ISLLM-->>ILLM: return backend_instance
    end
    ILLM-->>LA: Populate self.llms
```

**Sources:** [aios/llm_core/adapter.py:116-117](), [aios/llm_core/adapter.py:145-180](), [aios/llm_core/adapter.py:209-274]()

## Configuration and Invocation

### Configuration (config.yaml)

The `ConfigManager` [aios/config/config_manager.py:5-23]() reads the `llms` section of `config.yaml`.

- **API Keys:** Managed via `get_api_key(provider)` [aios/config/config_manager.py:109-150]().
- **LLM Configs:** Retrieved via `get_llms_config()` [aios/config/config_manager.py:152-163]().

### Invocation

The primary entry point for inference is `LLMAdapter.address_request()` [aios/llm_core/adapter.py:440-481]().

1. **Routing:** Selects a model index using `self.router.get_active_model_index()` [aios/llm_core/adapter.py:449]().
2. **Response Generation:** Calls `_get_model_response()` [aios/llm_core/adapter.py:456]().
3. **Execution:** Depending on the model type, it calls `litellm.completion()` [aios/llm_core/adapter.py:734](), `HfLocalBackend.generate()` [aios/llm_core/adapter.py:787](), or an `OpenAI` client [aios/llm_core/adapter.py:756]().

**Sources:** [aios/llm_core/adapter.py:440-481](), [aios/llm_core/adapter.py:672-800](), [aios/config/config_manager.py:152-163]()

---

# Page: Routing Strategies

# Routing Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ollama.yml](.github/workflows/test-ollama.yml)
- [.github/workflows/test-qdrant.yml](.github/workflows/test-qdrant.yml)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/llm_core/routing.py](aios/llm_core/routing.py)

</details>



## Purpose and Scope

This page documents the **routing strategies** used by the `LLMAdapter` to select which LLM backend should handle incoming requests. AIOS supports multiple LLM backends simultaneously (e.g., OpenAI, Ollama, vLLM), and the routing strategy determines how requests are distributed across these backends.

For information about the LLM backends themselves and how to configure them, see [LLM Backends](). For context management during LLM generation, see [Context Management for LLMs]().

**Sources:** [aios/llm_core/routing.py:1-47](), [aios/llm_core/adapter.py:60-109]()

---

## Overview

AIOS provides two routing strategies defined in the `RouterStrategy` class:

1. **Sequential Routing** (`sequential`): Round-robin distribution across configured models.
2. **Smart Routing** (`smart`): Cost and performance-aware selection using historical query data and linear programming.

The routing strategy is configured in `config.yaml` under `llms.router.strategy` and initialized when the `LLMAdapter` is created during system startup.

**Sources:** [aios/llm_core/routing.py:49-51](), [aios/llm_core/adapter.py:128-143]()

---

## Routing Strategy Selection Flow

The following diagram illustrates how the `LLMAdapter` selects and initializes the routing strategy based on the system configuration.

```mermaid
graph TD
    ConfigYAML["config.yaml<br/>llms.router.strategy"]
    InitLLM["initialize_llm_cores()<br/>runtime/launch.py"]
    LLMAdapter["LLMAdapter.__init__()<br/>aios/llm_core/adapter.py"]
    
    CheckStrategy{"routing_strategy == ?"}
    SeqRouter["SequentialRouting<br/>aios/llm_core/routing.py"]
    SmartRouter["SmartRouting<br/>aios/llm_core/routing.py"]
    
    ExecuteSyscalls["execute_llm_syscalls()<br/>aios/llm_core/adapter.py"]
    GetModelIdx["router.get_model_idxs()<br/>aios/llm_core/routing.py"]
    
    ConfigYAML --> InitLLM
    InitLLM --> LLMAdapter
    LLMAdapter --> CheckStrategy
    
    CheckStrategy -->|"sequential"| SeqRouter
    CheckStrategy -->|"smart"| SmartRouter
    
    SeqRouter --> ExecuteSyscalls
    SmartRouter --> ExecuteSyscalls
    
    ExecuteSyscalls --> GetModelIdx
    GetModelIdx --> ExecuteSyscalls
```

**Sources:** [aios/llm_core/adapter.py:128-143](), [aios/llm_core/adapter.py:331-396]()

---

## Sequential Routing

### How It Works

`SequentialRouting` implements a round-robin selection strategy. It iterates through a list of available language models and returns their corresponding index based on the query distribution.

**Algorithm:**
1. For each incoming query, examine the `selected_llm_list` provided by the request.
2. Compare the names in the list against `available_models` (extracted from `self.llm_configs`).
3. Return the index of the first matching model found in `self.llm_configs`.
4. If no match is found or the list is empty, it defaults to index 0.

**Sources:** [aios/llm_core/routing.py:53-121]()

### Implementation Details

```mermaid
graph LR
    Request["LLMQuery<br/>selected_llm_lists"]
    GetModelIdx["get_model_idxs()<br/>SequentialRouting.get_model_idxs"]
    
    subgraph "Selection Logic"
        IterateList["Iterate through<br/>selected_llm_list"]
        CheckAvail{"selected_llm['name'] in<br/>available_models?"}
        ReturnIdx["Return index in<br/>llm_configs"]
        DefaultIdx["Return index 0"]
    end
    
    Request --> GetModelIdx
    GetModelIdx --> IterateList
    IterateList --> CheckAvail
    CheckAvail -->|Yes| ReturnIdx
    CheckAvail -->|No| IterateList
    IterateList -->|"End of list"| DefaultIdx
```

**Key Code Entities:**

| Component | Location | Purpose |
|-----------|----------|---------|
| `SequentialRouting` class | [aios/llm_core/routing.py:53]() | Implements round-robin routing |
| `get_model_idxs()` | [aios/llm_core/routing.py:87-121]() | Core selection logic for batch queries |
| `self.llm_configs` | [aios/llm_core/routing.py:81]() | List of all configured model backends |

**Sources:** [aios/llm_core/routing.py:53-121]()

---

## Smart Routing

### How It Works

`SmartRouting` is a cost and performance-aware router. It uses a vector database of historical queries to predict the best model for a new request and optimizes the selection using linear programming to minimize cost while maintaining a specified model coverage.

**Algorithm:**
1. **Query Transformation**: Convert incoming message history into a single string using `messages_to_query()`.
2. **Historical Lookup**: Search the `QueryStore` (ChromaDB or Qdrant) for the top `k` similar historical queries.
3. **Live Pricing**: Fetch current token pricing for all models using `litellm.model_cost`.
4. **Optimization**: Solve a Linear Programming (LP) problem using the `pulp` library to minimize `TotalCost` while ensuring each model handles at least a `min_coverage` fraction of requests.

**Sources:** [aios/llm_core/routing.py:123-132](), [aios/llm_core/routing.py:182-191](), [aios/llm_core/routing.py:400-500]()

### QueryStore Architecture

The `QueryStore` handles the persistence and retrieval of query history. It supports automatic bootstrapping by downloading a prepared corpus from Google Drive if the local database is empty.

```mermaid
graph TB
    subgraph "SmartRouting Initialization"
        SmartRouter["SmartRouting.__init__()"]
        QueryStore["QueryStore.__init__()"]
        CheckBackend{"vector_db_backend?"}
        
        ChromaClient["chromadb.PersistentClient"]
        QdrantClient["QdrantClient"]
        
        CheckBootstrap{"Collection<br/>count == 0?"}
        Bootstrap["_bootstrap_from_drive()"]
        GDownload["gdown.download()"]
    end
    
    subgraph "Data Sources"
        DriveURL["bootstrap_url<br/>(from config.yaml)"]
        JSONLData["Query history<br/>(JSONL format)"]
        VectorDB["Vector Database<br/>(Chroma or Qdrant)"]
    end
    
    SmartRouter --> QueryStore
    QueryStore --> CheckBackend
    
    CheckBackend -->|"chroma"| ChromaClient
    CheckBackend -->|"qdrant"| QdrantClient
    
    ChromaClient --> CheckBootstrap
    QdrantClient --> CheckBootstrap
    
    CheckBootstrap -->|Yes| Bootstrap
    Bootstrap --> GDownload
    GDownload --> DriveURL
    DriveURL --> JSONLData
    JSONLData --> VectorDB
```

**Sources:** [aios/llm_core/routing.py:197-239](), [aios/llm_core/routing.py:265-281]()

### Cost Optimization and LP Solver

Smart routing uses the `pulp` library to define and solve the optimization problem.

*   **Objective**: `LpMinimize` the sum of `(InputTokens * InputCost + OutputTokens * OutputCost)` across all models.
*   **Constraints**:
    *   Each request must be assigned to exactly one model.
    *   Models must be present in the request's `selected_llm_list`.
    *   Model usage must meet `min_coverage` thresholds.

**Sources:** [aios/llm_core/routing.py:123-132](), [aios/llm_core/routing.py:400-500]()

### Message to Query Conversion

The `messages_to_query()` function converts complex message histories into search strings for the vector database using various strategies:

| Strategy | Logic |
|----------|-------|
| `last_user` | Returns the content of the most recent user message. |
| `concat_users` | Concatenates all user messages in the history. |
| `concat_all` | Concatenates all messages with role labels (e.g., "USER: ..."). |
| `summarize` | Uses a small LLM (`gpt-4o-mini`) to summarize the history into a concise query. |

**Sources:** [aios/llm_core/routing.py:140-180]()

---

## Configuration via config.yaml

Routing strategies are configured in the `llms` section of the `config.yaml` file.

```yaml
llms:
  models:
    - name: "gpt-4o-mini"
      backend: "openai"
    - name: "qwen3:1.7b"
      backend: "ollama"
  
  router:
    # Options: "sequential" or "smart"
    strategy: "smart"
    # Required for smart routing bootstrap
    bootstrap_url: "https://drive.google.com/file/d/..."
```

**Key Configuration Parameters:**

| Parameter | Description |
|-----------|-------------|
| `strategy` | Defines the routing class to instantiate in `LLMAdapter`. |
| `bootstrap_url` | The URL used by `SmartRouting._bootstrap_from_drive()` to fetch initial query data. |
| `VECTOR_DB_BACKEND` | Environment variable (or storage config) determining if `QueryStore` uses Chroma or Qdrant. |

**Sources:** [aios/config/config.yaml:14-68](), [aios/llm_core/adapter.py:128-143](), [aios/llm_core/routing.py:204-210]()

---

## Integration in LLMAdapter

The `LLMAdapter` acts as the orchestrator for the routing process during syscall execution.

1.  **Initialization**: In `__init__`, the adapter reads the configuration and creates either a `SequentialRouting` or `SmartRouting` instance.
2.  **Routing**: In `execute_llm_syscalls`, the adapter calls `self.router.get_model_idxs(selected_llm_lists, queries)`.
3.  **Dispatch**: The returned indices are used to group requests and send them to the appropriate `LLMBackend` via `ThreadPoolExecutor`.

**Sources:** [aios/llm_core/adapter.py:128-143](), [aios/llm_core/adapter.py:396-405](), [aios/llm_core/adapter.py:427-455]()

---

# Page: Context Management for LLMs

# Context Management for LLMs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aios/__init__.py](aios/__init__.py)
- [aios/context/__init__.py](aios/context/__init__.py)
- [aios/context/base.py](aios/context/base.py)
- [aios/context/simple_context.py](aios/context/simple_context.py)

</details>



## Overview

The Context Management system in AIOS enables **interruption and resumption** of LLM generation requests. This is critical for implementing fair scheduling policies (particularly Round Robin) where multiple agents share LLM resources and each request is given a fixed time slice.

The `SimpleContextManager` allows LLM generations to be paused mid-stream when a time limit is reached, with their state saved for later resumption. This ensures responsive multi-agent execution without requiring requests to fully complete before the next agent gets access.

**Scope**: This page covers the context management subsystem for LLM requests. For general LLM configuration and backend setup, see [LLM Backends](#3.1.1). For routing strategies, see [Routing Strategies](#3.1.2). For scheduler implementation details, see [Scheduler](#2.3).

**Sources**: [aios/context/simple_context.py:1-44]() | [aios/context/base.py:1-23]()

## Architecture Overview

The context management system bridges the gap between the scheduler's time-slicing logic and the LLM's generation loop.

```mermaid
graph TB
    subgraph "Natural Language Space (Input)"
        UserQuery["Agent Request<br/>'messages': List[Dict]"]
    end

    subgraph "Code Entity Space (Kernel)"
        RRScheduler["RRScheduler<br/>(aios/scheduler/rr_scheduler.py)"]
        LLMAdapter["LLMAdapter<br/>(aios/llm_core/adapter.py)"]
        
        subgraph "Context Management Core"
            BaseCM["BaseContextManager<br/>(aios/context/base.py)"]
            SimpleCM["SimpleContextManager<br/>(aios/context/simple_context.py)"]
            CtxDict["context_dict: Dict[pid, Any]"]
        end
        
        subgraph "LLM Backend (HF)"
            HFBackend["HfLocalBackend"]
            Tokenizer["model.tokenizer"]
            KV_Cache["past_key_values"]
        end
    end

    UserQuery --> RRScheduler
    RRScheduler -- "set_time_limit()" --> LLMAdapter
    LLMAdapter -- "generate_response_with_interruption()" --> SimpleCM
    SimpleCM -- "load_context(pid)" --> CtxDict
    SimpleCM -- "generate_with_time_limit_hf()" --> HFBackend
    HFBackend -- "yield tokens" --> SimpleCM
    SimpleCM -- "if time_limit exceeded" --> CtxDict
    SimpleCM -- "save KV_Cache" --> CtxDict

    SimpleCM -- "inherits" --> BaseCM
```

**Sources**: [aios/context/simple_context.py:16-50]() | [aios/context/base.py:6-23]() | [aios/scheduler/rr_scheduler.py:134-143]()

## Core Components

### BaseContextManager
The base class defines the interface and initializes the filesystem path for context persistence (though `SimpleContextManager` currently uses in-memory storage).

*   **`context_dir`**: Defaults to `aios/context/context_restoration` [aios/context/base.py:8-10]().
*   **Stubs**: Defines `start()`, `gen_snapshot()`, `gen_recover()`, and `stop()` [aios/context/base.py:12-23]().

### SimpleContextManager
The primary implementation used by the AIOS kernel. It maintains a `context_dict` to track the state of ongoing generations keyed by process ID (`pid`) [aios/context/simple_context.py:50]().

| Method | Role | Source |
| :--- | :--- | :--- |
| `get_streaming_completion_response` | Wraps LiteLLM/OpenAI calls to enable `stream=True` | [aios/context/simple_context.py:52-114]() |
| `process_completion_streaming_response` | Iterates through stream chunks until `time_limit` is hit | [aios/context/simple_context.py:116-146]() |
| `generate_with_time_limit_hf` | Manages the token loop and KV cache for local HF models | [aios/context/simple_context.py:163-285]() |
| `generate_response_with_interruption` | High-level dispatcher based on model type | [aios/context/simple_context.py:288-407]() |

**Sources**: [aios/context/simple_context.py:16-443]()

## Context Snapshot and Recovery

The system handles two distinct types of context depending on the LLM backend.

### 1. Local HuggingFace Models (Deep State)
For models running via `HfLocalBackend`, the manager performs a "deep" snapshot of the model's internal state.

```mermaid
graph LR
    subgraph "Context Snapshot Data Structure"
        tokens["generated_tokens<br/>(torch.Tensor)"]
        kv["past_key_values<br/>(tuple)"]
        idx["start_idx<br/>(int)"]
        ilen["input_length<br/>(int)"]
    end

    SimpleCM["SimpleContextManager"] -- "Saves to context_dict[pid]" --> tokens
    SimpleCM -- "Saves to context_dict[pid]" --> kv
    
    tokens -- "Restored in" --> HF_Loop["generate_with_time_limit_hf"]
    kv -- "Restored in" --> HF_Loop
```

*   **Recovery**: When a request is resumed, the manager checks `load_context(pid)`. If data exists, it restores the `past_key_values` (KV Cache) and `generated_tokens` to the model [aios/context/simple_context.py:186-194]().
*   **Snapshot**: If `time.time() - start_time > time_limit`, the loop breaks. The current `past_key_values` and generated tokens are stored back into `context_dict` [aios/context/simple_context.py:224-281]().

**Sources**: [aios/context/simple_context.py:163-285]()

### 2. API-Based Models (Shallow State)
For remote models (OpenAI, Anthropic via LiteLLM), the state is "shallow" because the kernel does not have access to the remote KV cache.

*   **Mechanism**: The manager uses streaming responses. It accumulates the string content in `completed_response` [aios/context/simple_context.py:134-140]().
*   **Interruption**: If the time limit is reached before the stream ends, `finished` is set to `False` [aios/context/simple_context.py:143-144]().
*   **Storage**: The accumulated string is stored in `context_dict[str(pid)]` [aios/context/simple_context.py:402-406]().

**Sources**: [aios/context/simple_context.py:116-146]() | [aios/context/simple_context.py:380-407]()

## Data Flow: Time-Sliced Generation

The following diagram illustrates how the `RRScheduler` and `SimpleContextManager` interact during a single time slice.

```mermaid
sequenceDiagram
    participant S as RRScheduler
    participant A as LLMAdapter
    participant CM as SimpleContextManager
    participant M as LLM Backend

    S->>A: execute_llm_syscalls(syscall, time_limit=1.0s)
    A->>CM: generate_response_with_interruption(pid, time_limit)
    CM->>CM: load_context(pid)
    
    alt is HuggingFace Model
        CM->>M: generate_with_time_limit_hf()
        loop Token Generation
            M->>CM: next_token
            CM->>CM: check time_limit
            Note over CM: If exceeded, break loop
        end
        CM->>CM: save_context(pid, KV_cache, tokens)
    else is API Model
        CM->>M: get_streaming_completion_response()
        loop Stream Processing
            M->>CM: delta_content
            CM->>CM: check time_limit
        end
        CM->>CM: save_context(pid, partial_string)
    end
    
    CM-->>A: (response, finished=False)
    A-->>S: return status
    S->>S: Re-queue syscall for next slice
```

**Sources**: [aios/context/simple_context.py:288-407]() | [aios/scheduler/rr_scheduler.py:134-143]() | [aios/llm_core/adapter.py:712-734]()

## Implementation Details

### Model Detection
The manager identifies HuggingFace models by checking for the presence of `model` and `tokenizer` attributes on the model object [aios/context/simple_context.py:159-160]().

### Tool Call Handling
Tool calls are currently treated as atomic operations. If `tools` are present in the request, the system disables streaming and ignores the time-slicing interruption mechanism, returning `finished=True` once the tool call is generated [aios/context/simple_context.py:360-378]().

### Context Cleanup
Once a generation is complete (either by reaching `max_tokens` or receiving an EOS token), the `clear_context(pid)` method is called to purge the stored state and free memory [aios/context/simple_context.py:431-443]().

**Sources**: [aios/context/simple_context.py:148-161]() | [aios/context/simple_context.py:360-378]() | [aios/context/simple_context.py:431-443]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/memory/base.py](aios/memory/base.py)
- [aios/memory/manager.py](aios/memory/manager.py)
- [aios/memory/note.py](aios/memory/note.py)
- [aios/memory/retrievers.py](aios/memory/retrievers.py)
- [tests/modules/test_qdrant_integration.py](tests/modules/test_qdrant_integration.py)

</details>



This page describes the memory subsystem of the AIOS kernel: the classes that store, retrieve, and manage agent memories, and how memory requests flow from an agent syscall to a vector database response.

This page covers the kernel-side memory implementation only. For the agent-side SDK APIs that agents use to make memory calls, see the Agent Framework Integration page ([Agent Framework Integration](#5.4)). For the vector database retrievers in detail, see [Vector Database Integration](#3.2.1). For detailed CRUD operation semantics, see [Memory Operations](#3.2.2). For the pluggable provider system (Mem0, Zep), see [Memory Providers](#3.2.3).

---

## Component Overview

The memory subsystem is composed of several layers that bridge agent requests to persistent storage:

1. **`MemoryManager`** — The high-level interface that handles pluggable providers (In-house, Mem0, Zep) [aios/memory/manager.py:19-38]().
2. **`BaseMemoryManager`** — The core implementation for the "in-house" memory provider [aios/memory/base.py:17-32]().
3. **`MemoryNote`** — The data structure representing a single unit of information [aios/memory/note.py:10-20]().
4. **Retrievers** — Backend-specific vector DB adapters (`ChromaRetriever` / `QdrantRetriever`) [aios/memory/retrievers.py:68-215]().

**Component hierarchy diagram:**

```mermaid
graph TD
    Scheduler["Scheduler"] -->|"calls address_request()"| MM["MemoryManager\naios/memory/manager.py"]
    MM -->|"delegates to"| Provider["MemoryProvider\n(ProviderFactory)"]
    Provider -->|"In-house"| BMM["BaseMemoryManager\naios/memory/base.py"]
    Provider -->|"External"| Ext["Mem0 / Zep Providers"]
    BMM -->|"stores/searches"| CR["ChromaRetriever\naios/memory/retrievers.py"]
    BMM -->|"stores/searches"| QR["QdrantRetriever\naios/memory/retrievers.py"]
    BMM -->|"reads/writes"| Dict["self.memories\nDict[str, MemoryNote]"]
    BMM -->|"instantiates"| MN["MemoryNote\naios/memory/note.py"]
    CR -->|"wraps"| ChromaDB["chromadb.Client"]
    QR -->|"wraps"| QdrantDB["QdrantClient"]
```

Sources: [aios/memory/manager.py:19-73](), [aios/memory/base.py:17-46](), [aios/memory/retrievers.py:68-148]()

---

## MemoryNote Data Structure

`MemoryNote` ([aios/memory/note.py:10-82]()) is the primary unit of storage. It encapsulates content, semantic metadata, and cross-agent sharing information.

| Field | Type | Default | Description |
|---|---|---|---|
| `content` | `str` | *(required)* | Primary text content of the memory |
| `id` | `str` | `uuid4()` | Unique identifier [aios/memory/note.py:53]() |
| `keywords` | `List[str]` | `[]` | Key terms extracted from content |
| `tags` | `List[str]` | `[]` | Additional classification labels |
| `category` | `str` | `"Uncategorized"` | High-level category |
| `context` | `str` | `"General"` | Broader domain or context |
| `timestamp` | `str` | now (`YYYYMMDDHHMM`) | Creation time |
| `metadata` | `Dict` | `{}` | Cross-agent fields (user_id, owner_agent, sharing_policy) [aios/memory/note.py:49]() |

The `return_params()` method ([aios/memory/note.py:74-88]()) serializes the note for transport or storage.

Sources: [aios/memory/note.py:10-88]()

---

## MemoryManager and Provider System

`MemoryManager` ([aios/memory/manager.py:19-155]()) acts as a high-level router. It uses a `ProviderFactory` to instantiate the backend specified in the configuration (defaulting to "in-house").

- **Initialization**: It reads `memory_config` and `storage_config` via the `global_config` singleton [aios/memory/manager.py:61-73]().
- **User Discovery**: It maintains `known_user_ids`, a set of user IDs observed in memory metadata. This allows the `ContextInjector` to discover cross-agent shared memories [aios/memory/manager.py:32-38]().
- **Backward Compatibility**: It maintains the same `address_request` interface as `BaseMemoryManager` to ensure seamless integration with the kernel scheduler [aios/memory/manager.py:157-174]().

Sources: [aios/memory/manager.py:19-73](), [aios/memory/manager.py:157-174]()

---

## Operation Dispatch

The `address_request(memory_syscall)` method routes incoming syscalls based on their `operation_type` [aios/memory/base.py:90-122]().

**Operation Mapping:**

| Operation type | Method | Description |
|---|---|---|
| `add_memory` | `add_memory()` | Adds a `MemoryNote` to both the retriever and local cache [aios/memory/base.py:124-150](). |
| `remove_memory` | `remove_memory()` | Deletes a memory by ID from the retriever and local cache [aios/memory/base.py:152-171](). |
| `update_memory` | `update_memory()` | Updates an existing memory's content and metadata [aios/memory/base.py:173-205](). |
| `get_memory` | `get_memory()` | Retrieves a specific `MemoryNote` from the local cache [aios/memory/base.py:207-224](). |
| `retrieve_memory` | `retrieve_memory()` | Performs semantic search via the retriever [aios/memory/base.py:226-258](). |

**Code Entity Mapping (Natural Language to Code):**

```mermaid
graph LR
    subgraph "Natural Language Operations"
        Add["Add Memory"]
        Search["Semantic Search"]
        Delete["Delete Memory"]
    end

    subgraph "Code Entities (aios/memory/base.py)"
        AddMethod["add_memory(memory_note)"]
        RetrieveMethod["retrieve_memory(query)"]
        RemoveMethod["remove_memory(memory_id)"]
    end

    subgraph "Code Entities (aios/memory/retrievers.py)"
        AddDoc["Retriever.add_document()"]
        SearchDoc["Retriever.search()"]
        DelDoc["Retriever.delete_document()"]
    end

    Add --> AddMethod --> AddDoc
    Search --> RetrieveMethod --> SearchDoc
    Delete --> RemoveMethod --> DelDoc
```

Sources: [aios/memory/base.py:90-258](), [aios/memory/retrievers.py:79-131]()

---

## Vector DB Backend Selection

The "in-house" provider uses either **ChromaDB** or **Qdrant** for vector storage. The selection is determined during `BaseMemoryManager` initialization [aios/memory/base.py:40-45]().

**Backend selection logic:**

```mermaid
flowchart LR
    Config["storage config\nvector_db_backend"] --> Check{"value?"}
    EnvVar["env: VECTOR_DB_BACKEND"] --> Check
    Check -->|"\"qdrant\""| QR["QdrantRetriever\naios/memory/retrievers.py"]
    Check -->|"anything else\nor not set"| CR["ChromaRetriever\naios/memory/retrievers.py"]
```

- **ChromaRetriever**: Uses an ephemeral, in-process ChromaDB client [aios/memory/retrievers.py:76-77]().
- **QdrantRetriever**: Connects to a remote Qdrant server using `QDRANT_HOST` and `QDRANT_PORT` [aios/memory/retrievers.py:143-148]().

For details on vector database configuration and search parameters, see [Vector Database Integration](#3.2.1).

Sources: [aios/memory/base.py:40-45](), [aios/memory/retrievers.py:68-161]()

---

## Request Lifecycle

The memory subsystem is integrated into the kernel's asynchronous request pipeline. Agents submit `MemorySyscall` objects which are queued and processed by the `MemoryManager`.

**End-to-end memory syscall path:**

```mermaid
sequenceDiagram
    participant Agent as "Agent (Cerebrum SDK)"
    participant Kernel as "POST /query (launch.py)"
    participant Queue as "MemoryRequestQueue"
    participant Sched as "Scheduler"
    participant MM as "MemoryManager"
    participant BMM as "BaseMemoryManager"
    participant Retriever as "Retriever (Chroma/Qdrant)"

    Agent->>Kernel: "MemorySyscall"
    Kernel->>Queue: "addMessage()"
    Sched->>Queue: "getMessage()"
    Sched->>MM: "address_request()"
    MM->>BMM: "address_request()"
    BMM->>Retriever: "add_document / search"
    Retriever-->>BMM: "Vector Data"
    BMM-->>MM: "MemoryResponse"
    MM-->>Sched: "MemoryResponse"
    Sched-->>Agent: "syscall.response"
```

For detailed information on specific memory operations and the query structure, see [Memory Operations](#3.2.2). For information on switching between Mem0, Zep, and In-house providers, see [Memory Providers](#3.2.3).

Sources: [aios/memory/manager.py:157-184](), [aios/memory/base.py:90-122]()

---

# Page: Vector Database Integration

# Vector Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/memory/base.py](aios/memory/base.py)
- [aios/memory/providers/in_house.py](aios/memory/providers/in_house.py)
- [aios/memory/retrievers.py](aios/memory/retrievers.py)
- [tests/modules/test_qdrant_integration.py](tests/modules/test_qdrant_integration.py)

</details>



## Purpose and Scope

This page documents AIOS's integration with vector databases for semantic retrieval. The primary focus is the `ChromaRetriever` and `QdrantRetriever` classes in `aios/memory/retrievers.py`, which back the Memory Manager. The same backends are also used by the Storage Manager's LSFS for file content indexing. For memory CRUD operations that use these retrievers, see page 3.2.2. For LSFS file indexing details, see page 3.3.1.

AIOS supports two vector database backends: **ChromaDB** (default, local-only) and **QdrantDB** (supports remote servers). Both provide identical functionality through a common interface, enabling seamless backend switching via configuration.

---

## System Architecture

### Vector Database Usage Across Modules

**Figure: Backend selection and consumer relationships**

```mermaid
graph TB
    subgraph "aios/config/config_manager.py"
        EnvVar["VECTOR_DB_BACKEND"]
        ConfigMgr["global_config.get_storage_config()"]
    end

    subgraph "aios/memory/base.py"
        BaseMemoryManager["BaseMemoryManager.__init__"]
    end

    subgraph "aios/memory/retrievers.py"
        ChromaRetriever["ChromaRetriever\ncollection='memories'"]
        QdrantRetriever["QdrantRetriever\ncollection='memories'"]
    end

    subgraph "aios/storage/filesystem/vector_db.py"
        get_vector_db["get_vector_db(mount_dir)"]
        ChromaDB["ChromaDB\ncollection=agent_name"]
        QdrantDB["QdrantDB\ncollection=agent_name"]
    end

    subgraph "aios/storage/filesystem/lsfs.py"
        LSFS["LSFS.__init__"]
    end

    EnvVar --> ConfigMgr
    ConfigMgr --> BaseMemoryManager
    ConfigMgr --> get_vector_db

    BaseMemoryManager -->|"backend==chroma"| ChromaRetriever
    BaseMemoryManager -->|"backend==qdrant"| QdrantRetriever

    LSFS --> get_vector_db
    get_vector_db -->|"backend==chroma"| ChromaDB
    get_vector_db -->|"backend==qdrant"| QdrantDB
```

Sources: [aios/memory/base.py:33-46](), [aios/storage/filesystem/vector_db.py:291-296](), [aios/memory/retrievers.py:68-132](), [aios/memory/retrievers.py:134-215]()

---

## Backend Selection and Configuration

### Selection Mechanism

The vector database backend is selected at runtime via the `get_vector_db()` factory function (storage) or direct retriever instantiation (memory).

**Selection Logic**:
1. Read `storage_config.vector_db_backend` from `global_config.get_storage_config()`.
2. Fall back to `VECTOR_DB_BACKEND` environment variable.
3. Default to `"chroma"` if neither is set.

Sources: [aios/memory/base.py:40-45](), [aios/memory/providers/in_house.py:51-60](), [aios/storage/filesystem/vector_db.py:291-296]()

### Configuration Parameters

#### ChromaDB Configuration
ChromaDB requires minimal configuration. In the memory module, it uses an in-memory client.
- **Memory** (`ChromaRetriever`): Uses `chromadb.Client(Settings(allow_reset=True))`.

Sources: [aios/memory/retrievers.py:76-77]()

#### QdrantDB Configuration
QdrantDB parameters are fetched from `global_config.get_storage_config()` or environment variables:

| Parameter | Environment Variable | Config Key | Default |
|-----------|---------------------|------------|---------|
| Host | `QDRANT_HOST` | `qdrant_host` | `localhost` |
| Port | `QDRANT_PORT` | `qdrant_port` | `6333` |
| API Key | `QDRANT_API_KEY` | `qdrant_api_key` | `None` |
| Embedding Model | `QDRANT_EMBEDDING_MODEL` | `qdrant_model_name` | `sentence-transformers/all-MiniLM-L6-v2` |

Sources: [aios/memory/retrievers.py:143-150](), [aios/storage/filesystem/vector_db.py:188-193]()

---

## Memory Management Integration

### Retriever Classes

The memory subsystem uses `ChromaRetriever` and `QdrantRetriever` from `aios/memory/retrievers.py`. Both implement a standard interface: `add_document`, `delete_document`, and `search`.

**Figure: Retriever Method Implementation**

```mermaid
graph LR
    subgraph "aios/memory/retrievers.py"
        subgraph "ChromaRetriever"
            CR_add["add_document(document, metadata, doc_id)"]
            CR_del["delete_document(doc_id)"]
            CR_srch["search(query, k=5)"]
        end
        subgraph "QdrantRetriever"
            QR_add["add_document(document, metadata, doc_id)"]
            QR_del["delete_document(doc_id)"]
            QR_srch["search(query, k=5)"]
        end
    end

    BMM["BaseMemoryManager\n(aios/memory/base.py)"] -->|"self.retriever"| CR_add
    BMM -->|"self.retriever"| QR_add
```

Sources: [aios/memory/retrievers.py:79-131](), [aios/memory/retrievers.py:162-215](), [aios/memory/base.py:148-174]()

#### `add_document(document, metadata, doc_id)`
Adds text content and associated metadata to the vector store.
- **Chroma**: Converts list metadata (keywords/tags) into comma-separated strings to comply with ChromaDB requirements.
- **Qdrant**: Generates a UUIDv5 from the `doc_id` for Qdrant's point ID and stores the original ID in the payload.

Sources: [aios/memory/retrievers.py:88-99](), [aios/memory/retrievers.py:170-185]()

#### `delete_document(doc_id)`
Removes a document from the collection.
- **Chroma**: Uses `self.collection.delete(ids=[doc_id])`.
- **Qdrant**: Derives the same UUIDv5 and calls `self.client.delete`.

Sources: [aios/memory/retrievers.py:101-107](), [aios/memory/retrievers.py:187-193]()

#### `search(query, k=5)`
Performs semantic search.
- **Chroma**: Returns a dictionary containing `ids`, `metadatas`, and `documents`. It splits comma-separated strings back into lists for `keywords` and `tags`.
- **Qdrant**: Uses `self.client.query_points`. It maps the results to a structure similar to Chroma's for compatibility.

Sources: [aios/memory/retrievers.py:109-131](), [aios/memory/retrievers.py:195-215]()

---

## Data Flow: Memory Operations

When an agent submits a `MemorySyscall`, the `BaseMemoryManager` (or `InHouseProvider`) dispatches the request to the configured retriever.

**Figure: Memory Retrieval Flow**

```mermaid
sequenceDiagram
    participant Agent as "Agent/SyscallExecutor"
    participant BMM as "BaseMemoryManager"
    participant Ret as "Retriever (Chroma/Qdrant)"
    participant VDB as "Vector Database Engine"

    Agent->>BMM: address_request(retrieve_memory)
    BMM->>Ret: search(query_content, k)
    Ret->>VDB: Similarity Search (Embedding)
    VDB-->>Ret: Top K Results (IDs + Metadata)
    Ret-->>BMM: Results Dictionary
    BMM->>BMM: Lookup MemoryNotes in self.memories[id]
    BMM-->>Agent: MemoryResponse(success=True, search_results)
```

Sources: [aios/memory/base.py:90-122](), [aios/memory/base.py:289-328](), [aios/memory/providers/in_house.py:195-230]()

---

## Integration with Storage (LSFS)

The `Local Semantic File System (LSFS)` uses the same backend switch but through the `get_vector_db` factory in `aios/storage/filesystem/vector_db.py`.

- **ChromaDB (Storage)**: Uses `chromadb.PersistentClient` to ensure file indices persist on disk within the `mount_dir`.
- **QdrantDB (Storage)**: Connects to the same Qdrant server used by memory but creates unique collections based on the agent name.

Sources: [aios/storage/filesystem/vector_db.py:10-17](), [aios/storage/filesystem/vector_db.py:184-193](), [aios/storage/filesystem/lsfs.py:35-40]()

---

## Testing Integration

Integration tests verify the functionality of the Qdrant backend specifically, ensuring that the retriever and the storage-level vector DB work correctly with a live Qdrant instance.

- **Retriever Basic Operations**: Tests `add_document`, `search`, and `delete_document` using `QdrantRetriever`.
- **Cross-Module Data Flow**: Verifies that documents added via the storage `vector_db` are searchable by the `retriever` if they share a collection.

Sources: [tests/modules/test_qdrant_integration.py:44-63](), [tests/modules/test_qdrant_integration.py:85-101]()

---

# Page: Memory Operations

# Memory Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/memory.py](aios/hooks/modules/memory.py)
- [aios/hooks/types/memory.py](aios/hooks/types/memory.py)
- [aios/memory/base.py](aios/memory/base.py)
- [aios/memory/note.py](aios/memory/note.py)
- [aios/memory/providers/__init__.py](aios/memory/providers/__init__.py)
- [aios/memory/providers/factory.py](aios/memory/providers/factory.py)
- [aios/memory/retrievers.py](aios/memory/retrievers.py)
- [tests/modules/test_qdrant_integration.py](tests/modules/test_qdrant_integration.py)

</details>



This page documents the memory CRUD operations exposed by `BaseMemoryManager`, the `MemoryNote` data structure, and semantic retrieval via `MemoryQuery`. It covers the in-process memory store and how each operation interacts with the backing vector database.

For information on the vector database backends (ChromaDB and Qdrant) that power semantic retrieval, see [Vector Database Integration](#3.2.1). For an overview of the memory subsystem and how `MemoryManager` fits into the kernel's resource management layer, see [Memory Management](#3.2).

---

## The `MemoryNote` Data Structure

Each unit of stored memory is represented by a `MemoryNote` instance, defined in [aios/memory/note.py:10-72](). It encapsulates core content, temporal data, and semantic metadata used for organization and retrieval.

| Field | Type | Default | Description |
|---|---|---|---|
| `content` | `str` | *(required)* | The primary text body of the memory |
| `id` | `Optional[str]` | `uuid.uuid4()` | Unique identifier; auto-generated if not supplied |
| `keywords` | `Optional[List[str]]` | `[]` | Key terms extracted from or associated with the content |
| `tags` | `Optional[List[str]]` | `[]` | Additional classification labels |
| `category` | `Optional[str]` | `"Uncategorized"` | Top-level classification bucket |
| `context` | `Optional[str]` | `"General"` | Broader domain or situational context |
| `timestamp` | `Optional[str]` | current time | Creation time, format `YYYYMMDDHHMM` |
| `last_accessed` | `Optional[str]` | current time | Last retrieval time, format `YYYYMMDDHHMM` |
| `links` | `Optional[Dict]` | `[]` | References to related memory IDs |
| `retrieval_count` | `Optional[int]` | `0` | How many times this note has been fetched |
| `evolution_history` | `Optional[List]` | `[]` | Record of prior versions or change events |
| `metadata` | `Optional[Dict]` | `{}` | Cross-agent metadata (owner, sharing policy, etc.) |

The method `return_params()` [aios/memory/note.py:74-88]() serializes all fields into a plain `dict`, used when returning memory contents to callers.

Sources: [aios/memory/note.py:1-89]()

---

## Internal Storage Architecture

`BaseMemoryManager` [aios/memory/base.py:17-46]() maintains two parallel stores:

- **`self.memories`** — a plain Python `dict` mapping `memory_id → MemoryNote`. Used for direct ID-based lookups and updates.
- **`self.retriever`** — either a `ChromaRetriever` or `QdrantRetriever` instance, used for embedding-based semantic similarity search.

The vector database backend is selected at initialization time based on the `vector_db_backend` key in the storage configuration (or the `VECTOR_DB_BACKEND` environment variable), defaulting to `"chroma"` [aios/memory/base.py:40-45]().

**MemoryManager and BaseMemoryManager Relationship**

```mermaid
classDiagram
    class MemoryManager {
        +memory_manager: BaseMemoryManager
        +address_request(agent_request)
    }
    class BaseMemoryManager {
        +memories: Dict
        +retriever: ChromaRetriever | QdrantRetriever
        +address_request(memory_syscall)
        +add_memory(memory_note)
        +remove_memory(memory_id)
        +update_memory(memory_note)
        +get_memory(memory_id)
        +retrieve_memory(memory_query)
        +_retrieve_memory_raw(memory_query)
        +_analyze_query_to_memory(query)
    }
    class MemoryNote {
        +content: str
        +id: str
        +keywords: List
        +tags: List
        +category: str
        +context: str
        +timestamp: str
        +last_accessed: str
        +links: Dict
        +retrieval_count: int
        +evolution_history: List
        +return_params()
    }
    class ChromaRetriever {
        +add_document()
        +delete_document()
        +search()
    }
    class QdrantRetriever {
        +add_document()
        +delete_document()
        +search()
    }
    MemoryManager --> BaseMemoryManager : "delegates to"
    BaseMemoryManager --> MemoryNote : "stores"
    BaseMemoryManager --> ChromaRetriever : "vector search (chroma)"
    BaseMemoryManager --> QdrantRetriever : "vector search (qdrant)"
```

Sources: [aios/memory/base.py:33-46](), [aios/memory/manager.py:1-44](), [aios/memory/note.py:10-72]()

---

## Operation Dispatch: `address_request`

All memory syscalls enter through `address_request` [aios/memory/base.py:90-122](), which inspects the `operation_type` field of the incoming `MemoryQuery` and routes to the appropriate method.

**Syscall Dispatch Flow**

```mermaid
flowchart TD
    SC["MemorySyscall"] --> AR["BaseMemoryManager\n.address_request()"]
    AR --> OT{"query.operation_type"}
    OT -->|"add_memory"| AM["add_memory(memory_note)"]
    OT -->|"remove_memory"| RM["remove_memory(memory_id)"]
    OT -->|"update_memory"| UM["update_memory(memory_note)"]
    OT -->|"get_memory"| GM["get_memory(memory_id)"]
    OT -->|"retrieve_memory"| REM["retrieve_memory(memory_query)"]
    OT -->|"retrieve_memory_raw"| RAW["_retrieve_memory_raw(memory_query)"]
    OT -->|"other"| ERR["raises ValueError"]
```

For `add_memory` and `update_memory`, the query is first converted to a `MemoryNote` via `_analyze_query_to_memory` [aios/memory/base.py:48-88](). For `remove_memory` and `get_memory`, only `memory_id` is extracted directly from `query.params`.

Sources: [aios/memory/base.py:90-122]()

---

## `MemoryQuery` Parameters

`MemoryQuery` is defined in the Cerebrum SDK (`cerebrum.memory.apis`). Its two key fields consumed by `BaseMemoryManager` are:

| Field | Usage |
|---|---|
| `operation_type` | Selects the CRUD method to invoke |
| `params` | Dict of operation-specific arguments (see per-operation tables below) |

The `_analyze_query_to_memory` method [aios/memory/base.py:48-88]() extracts a `MemoryNote` from `params`. Valid keys it recognizes: `content`, `id`, `keywords`, `links`, `retrieval_count`, `timestamp`, `last_accessed`, `context`, `evolution_history`, `category`, `tags`. It also handles nested `metadata` dictionaries [aios/memory/base.py:65-85]().

---

## CRUD Operations

### `add_memory`

[aios/memory/base.py:124-150]()

Stores a new `MemoryNote` in both `self.memories` and the vector database.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `content` | `str` | Text body to store and embed |

**Returns:** `MemoryResponse(success=True, memory_id=<id>)` [aios/memory/base.py:150]()

The metadata written to the vector DB includes `context`, `keywords`, `tags`, `category`, and `timestamp`. Lists are serialized to comma-separated strings to comply with ChromaDB metadata constraints [aios/memory/retrievers.py:87-93]().

---

### `remove_memory`

[aios/memory/base.py:152-171]()

Deletes a memory note by its ID from both `self.memories` and the vector database.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `memory_id` | `str` | ID of the note to delete |

**Returns:**
- `MemoryResponse(success=True, memory_id=<id>)` if found and deleted [aios/memory/base.py:170]()
- `MemoryResponse(success=False, error="Memory not found")` if ID was not present [aios/memory/base.py:171]()

---

### `update_memory`

[aios/memory/base.py:173-232]()

Partially updates an existing memory note. Fields not present in the incoming `MemoryNote` are preserved from the stored copy. Internally, the update performs a delete-then-re-add in the vector database to replace the embedding [aios/memory/base.py:228-229]().

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `id` or `memory_id` | `str` | ID of the note to update |
| `content` | `str` | New text content (applied if not `None`) |

---

### `get_memory`

[aios/memory/base.py:234-253]()

Retrieves a single memory note by its exact ID from `self.memories` (no vector search).

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `memory_id` | `str` | ID of the note to fetch |

**Returns:**
- `MemoryResponse(success=True, content=<content>, metadata={...})` [aios/memory/base.py:248-251]()
- `MemoryResponse(success=False, error="Memory not found")` [aios/memory/base.py:253]()

---

### `retrieve_memory` (Semantic Search)

[aios/memory/base.py:289-328]()

Performs embedding-based similarity search. Returns the top-`k` most semantically similar notes to the query string.

**Required `params`:**

| Key | Type | Description |
|---|---|---|
| `content` | `str` | Query text to search against stored embeddings |
| `k` | `int` | Maximum number of results to return |

The IDs from search results are resolved against `self.memories` to reconstitute the full `MemoryNote` objects before serialization [aios/memory/base.py:308-316]().

---

## Data Flow for `add_memory` and `retrieve_memory`

**Adding and Retrieving Memory Notes**

```mermaid
sequenceDiagram
    participant Agent as "Agent (via MemorySyscall)"
    participant BMM as "BaseMemoryManager"
    participant Dict as "self.memories (Dict)"
    participant VDB as "ChromaRetriever / QdrantRetriever"

    Note over Agent,VDB: add_memory
    Agent->>BMM: "address_request(syscall) [add_memory]"
    BMM->>BMM: "_analyze_query_to_memory(query)"
    BMM->>VDB: "retriever.add_document(content, metadata, id)"
    BMM->>Dict: "memories[id] = memory_note"
    BMM-->>Agent: "MemoryResponse(success=True, memory_id)"

    Note over Agent,VDB: retrieve_memory
    Agent->>BMM: "address_request(syscall) [retrieve_memory]"
    BMM->>VDB: "retriever.search(content, k)"
    VDB-->>BMM: "{ids, metadatas, documents}"
    BMM->>Dict: "memories.get(doc_id) for each id"
    Dict-->>BMM: "List[MemoryNote]"
    BMM-->>Agent: "MemoryResponse(success=True, search_results)"
```

Sources: [aios/memory/base.py:124-150](), [aios/memory/base.py:289-328]()

---

## Operation Summary Table

| `operation_type` | Method | Input | Output |
|---|---|---|---|
| `"add_memory"` | `add_memory(memory_note)` | `MemoryNote` | `MemoryResponse(success, memory_id)` |
| `"remove_memory"` | `remove_memory(memory_id)` | `str` | `MemoryResponse(success, memory_id)` |
| `"update_memory"` | `update_memory(memory_note)` | `MemoryNote` | `MemoryResponse(success, memory_id)` |
| `"get_memory"` | `get_memory(memory_id)` | `str` | `MemoryResponse(success, content, metadata)` |
| `"retrieve_memory"` | `retrieve_memory(memory_query)` | `MemoryQuery` | `MemoryResponse(success, search_results)` |
| `"retrieve_memory_raw"` | `_retrieve_memory_raw(memory_query)` | `MemoryQuery` | `List[MemoryNote]` |

Sources: [aios/memory/base.py:90-328]()

---

# Page: Memory Providers

# Memory Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/agent.py](aios/hooks/modules/agent.py)
- [aios/memory/context_injector.py](aios/memory/context_injector.py)
- [aios/memory/conversation_extractor.py](aios/memory/conversation_extractor.py)
- [aios/memory/memory_formatter.py](aios/memory/memory_formatter.py)
- [aios/memory/providers/base.py](aios/memory/providers/base.py)
- [aios/memory/providers/in_house.py](aios/memory/providers/in_house.py)
- [aios/memory/providers/mem0.py](aios/memory/providers/mem0.py)
- [aios/memory/providers/zep.py](aios/memory/providers/zep.py)
- [docs/memory-providers.md](docs/memory-providers.md)

</details>



AIOS implements a pluggable memory provider system that abstracts the underlying storage and retrieval logic from the core kernel. This allows agents to utilize different memory backends—ranging from local vector databases to cloud-based AI memory services—without modifying their implementation [docs/memory-providers.md:1-4]().

## Provider Architecture

The memory subsystem is built around a factory pattern where the `MemoryManager` dispatches operations to a specific `MemoryProvider` implementation based on the `config.yaml` settings [aios/memory/providers/base.py:130-140]().

### Memory Provider Interface
All providers must inherit from the `MemoryProvider` abstract base class and implement the following core operations:

| Method | Description |
| :--- | :--- |
| `initialize(config)` | Configures the backend client and resolves API keys [aios/memory/providers/base.py:143-159](). |
| `add_memory(memory_note)` | Persists a `MemoryNote` to the backend [aios/memory/providers/base.py:162-173](). |
| `retrieve_memory(query)` | Performs semantic search and returns a `MemoryResponse` [aios/memory/providers/zep.py:151-157](). |
| `remove_memory(memory_id)` | Deletes a specific memory entry [aios/memory/providers/base.py:176-186](). |
| `update_memory(memory_note)` | Modifies existing memory content or metadata [aios/memory/providers/base.py:189-200](). |

### Class Hierarchy and Data Flow

The following diagram illustrates how the `MemoryManager` interacts with various provider implementations to bridge the gap between agent syscalls and physical storage.

**Memory Provider Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (Agent/User)"
        A["Agent Query (LLMQuery)"]
        B["User Conversation Turn"]
    end

    subgraph "Code Entity Space (Kernel)"
        C["MemoryManager (aios/memory/manager.py)"]
        D["MemoryProvider (aios/memory/providers/base.py)"]
        
        subgraph "Implementations"
            E["InHouseProvider (aios/memory/providers/in_house.py)"]
            F["Mem0Provider (aios/memory/providers/mem0.py)"]
            G["ZepProvider (aios/memory/providers/zep.py)"]
        end

        H["ChromaRetriever / QdrantRetriever"]
        I["Mem0 Client (External)"]
        J["Zep Cloud Graph API"]
    end

    A -->|Syscall| C
    C -->|dispatch| D
    D -.->|Inherits| E
    D -.->|Inherits| F
    D -.->|Inherits| G
    
    E --> H
    F --> I
    G --> J
```
Sources: [aios/memory/providers/base.py:130-140](), [aios/memory/providers/in_house.py:20-30](), [aios/memory/providers/mem0.py:26-38](), [aios/memory/providers/zep.py:28-35]()

## Supported Providers

### 1. In-House Provider
The default provider for AIOS. it wraps the native `ChromaRetriever` or `QdrantRetriever` to provide local vector storage [aios/memory/providers/in_house.py:2-6](). It supports persistence to local disk and preserves cross-agent metadata fields like `owner_agent` and `sharing_policy` [aios/memory/providers/in_house.py:91-100]().

### 2. Mem0 Provider
Integrates the `mem0ai` library for AI-native memory management. It features automatic memory extraction and intelligent organization [aios/memory/providers/mem0.py:2-7]().
*   **Initialization**: Resolves API keys for OpenAI/Anthropic and configures a `PersistentClient` for ChromaDB to ensure data is stored at `.mem0/chroma` [aios/memory/providers/mem0.py:97-134]().
*   **Search**: Uses the Mem0 client's search capabilities scoped by `user_id` and `agent_id` [aios/memory/providers/mem0.py:32-37]().

### 3. Zep Provider
Utilizes the Zep Cloud Graph API (compatible with the free tier). It stores memories as "graph episodes" rather than simple vectors [aios/memory/providers/zep.py:3-13]().
*   **Extraction**: Automatically derives structured facts from text [docs/memory-providers.md:207-208]().
*   **Limitation**: The `remove_memory` operation is a soft no-op on the Zep free tier as there is no delete endpoint available [aios/memory/providers/zep.py:107-119]().

## Configuration and Runtime Switching

Providers are configured in `aios/config/config.yaml`. The system supports switching the active provider at runtime by updating the config and triggering a kernel refresh.

**Configuration Example**
```yaml
memory:
  provider: "mem0"  # Options: "in-house", "mem0", "zep"
  auto_inject: true
  max_injected_memories: 5
  mem0:
    llm:
      provider: "ollama"
      config:
        model: "qwen2.5:7b"
```
Sources: [docs/memory-providers.md:19-24](), [docs/memory-providers.md:62-80]()

**Runtime Switching Flow**
1.  Update `memory.provider` in `config.yaml` [docs/memory-providers.md:106]().
2.  Issue a `POST /core/refresh` syscall to the kernel [docs/memory-providers.md:109]().
3.  The `ConfigManager` reloads the section, and `MemoryManager` re-initializes the provider factory [aios/memory/providers/base.py:143-148]().

## Personalization Pipeline

The personalization pipeline consists of the `ContextInjector`, `MemoryFormatter`, and `ConversationExtractor`. This pipeline ensures LLM queries are enriched with relevant history.

### ContextInjector
The `ContextInjector` intercepts `LLMQuery` objects. It performs a two-stage retrieval:
1.  **Own Memories**: Retrieves memories scoped to the requesting `agent_name` [aios/memory/context_injector.py:127-140]().
2.  **Shared Memories**: Derives a `user_id` from existing memories or the registry and retrieves shared memories from other agents belonging to the same user [aios/memory/context_injector.py:151-160]().

### MemoryFormatter
The `MemoryFormatter` is a pure function that converts structured JSON memory content into natural language sentences based on the `memory_type` metadata [aios/memory/memory_formatter.py:2-6]().

| Memory Type | Transformation Logic |
| :--- | :--- |
| `profile` | Uses templates like "Their name is {value}" [aios/memory/memory_formatter.py:23-28](). |
| `task_context` | Formats project goals and blockers [aios/memory/memory_formatter.py:39-45](). |
| `conversation` | Returned as raw text [aios/memory/memory_formatter.py:182-183](). |

### Personalization Data Flow
The following diagram shows the transformation of a raw LLM request into a personalized prompt.

**Personalization Pipeline Flow**
```mermaid
sequenceDiagram
    participant A as Agent (SDK)
    participant K as Kernel (SyscallExecutor)
    participant CI as ContextInjector
    participant MP as MemoryProvider
    participant MF as MemoryFormatter
    participant L as LLM Core

    A->>K: LLMSyscall(LLMQuery)
    K->>CI: inject(agent_name, query)
    CI->>MP: retrieve_memory(user_text, agent_name)
    MP-->>CI: List[MemoryNote]
    loop Each Memory
        CI->>MF: format_memory(content, metadata)
        MF-->>CI: Natural Language Sentence
    end
    CI->>CI: Prepend System Message to query.messages
    CI-->>K: (Personalized Query, Diagnostics)
    K->>L: Execute LLM Request
```
Sources: [aios/memory/context_injector.py:56-78](), [aios/memory/memory_formatter.py:158-171](), [aios/memory/conversation_extractor.py:43-49]()

---

# Page: Storage Management

# Storage Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/storage.py](aios/storage/storage.py)
- [scripts/run_litellm.py](scripts/run_litellm.py)
- [tests/modules/agent_load/agent_load_api_test.py](tests/modules/agent_load/agent_load_api_test.py)
- [tests/modules/llm/llm_api_test.py](tests/modules/llm/llm_api_test.py)
- [tests/modules/storage/storage_api_test.py](tests/modules/storage/storage_api_test.py)

</details>



This page describes the storage subsystem of AIOS: the `StorageManager` interface, how agent storage requests are dispatched and handled, and the response normalization contract. It covers the two source files that form the subsystem boundary (`aios/storage/storage.py` and `aios/storage/filesystem/lsfs.py`) together with the vector database adapters.

- For the deeper dive into the LSFS internals (watchdog observer, Redis versioning, mount system), see [LSFS Architecture](#3.3.1).
- For a reference of every LSFS operation with parameters and return values, see [File Operations](#3.3.2).
- For how storage syscalls are enqueued and routed from the kernel, see [System Call Mechanism](#2.2) and [Request Queues](#2.4).
- For the AIOS Terminal, which uses the storage subsystem interactively, see [Terminal Interface](#6).

---

## Purpose

The storage subsystem gives AIOS agents a structured, persistent, and semantically searchable file store. Rather than raw POSIX file access, agents send typed storage syscalls to the kernel. The kernel routes these through `StorageManager`, which delegates to the **Local Semantic File System (LSFS)**. LSFS combines a conventional filesystem with a vector database index and an optional Redis-backed version history.

---

## Subsystem Structure

**Component diagram: Storage subsystem classes**

```mermaid
graph TD
    A["StorageSyscall\n(kernel queue)"] --> B["StorageManager\naios/storage/storage.py"]
    B --> C["LSFS\naios/storage/filesystem/lsfs.py"]
    C --> D["get_vector_db()\naios/storage/filesystem/vector_db.py"]
    C --> E["redis.Redis\n(version history)"]
    C --> F["watchdog.Observer\n(FileChangeHandler)"]
    D --> G["ChromaDB"]
    D --> H["QdrantDB"]
    B --> I["StorageResponse\ncerebrum.storage.apis"]
```

Sources: [aios/storage/storage.py:1-42](), [aios/storage/filesystem/lsfs.py:1-68](), [aios/storage/filesystem/vector_db.py:291-296]()

---

## StorageManager

`StorageManager` ([aios/storage/storage.py:11-41]()) is the single entry point exposed to the kernel. It owns one filesystem backend instance.

### Constructor

```python
StorageManager(root_dir, use_vector_db=True, filesystem_type="lsfs")
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `root_dir` | `str` | required | Absolute path used as the root of the agent file store |
| `use_vector_db` | `bool` | `True` | Whether to index file content into the vector DB |
| `filesystem_type` | `str` | `"lsfs"` | Selects the backend; currently only `"lsfs"` is implemented |

The constructor calls `os.makedirs(self.root_dir, exist_ok=True)` and instantiates `LSFS(root_dir, use_vector_db)`.

Sources: [aios/storage/storage.py:11-18]()

### `address_request`

```python
StorageManager.address_request(agent_request) → StorageResponse
```

This is the single method called by the scheduler. It:

1. Passes `agent_request` directly to `self.filesystem.address_request(agent_request)` [aios/storage/storage.py:21]().
2. Normalizes the raw result (which may be a `dict`, `list`, `tuple`, or `None`) into a plain string [aios/storage/storage.py:23-36]().
3. Wraps the string in a `StorageResponse(response_message=result_str, finished=True)` and returns it [aios/storage/storage.py:38-41]().

**Normalization rules applied in** [aios/storage/storage.py:23-37]():

| Raw result type | Normalized string |
|---|---|
| `dict` or `list` or `tuple` | `json.dumps(result)` |
| Empty `list` or `tuple` | `"No documents found"` |
| `None` | `"Operation completed with no result"` |
| Empty `str` (`""`) | `"Operation completed with empty result"` |
| Everything else | `str(result)` |

Sources: [aios/storage/storage.py:20-41]()

---

## LSFS

`LSFS` implements the Local Semantic File System. It is instantiated by `StorageManager` and is the component that actually touches the filesystem, vector DB, and Redis.

### Initialization

During `__init__`, LSFS obtains a vector DB instance, opens a `redis.Redis` connection on `localhost:6379`, and starts a `watchdog.Observer` to monitor file changes. It also initializes thread-safe locking mechanisms for file operations.

Sources: [aios/storage/filesystem/lsfs.py:35-68]()

### `address_request` Dispatch

`LSFS.address_request(agent_request)` reads `agent_request.query.operation_type` and calls the corresponding method.

**Dispatch table diagram**

```mermaid
flowchart TD
    AR["LSFS.address_request(agent_request)"] --> OT{"operation_type"}
    OT -->|"mount"| M["sto_mount(collection_name, root_dir)"]
    OT -->|"create_file"| CF["sto_create_file(file_path, collection_name)"]
    OT -->|"create_dir"| CD["sto_create_directory(dir_name, dir_path, collection_name)"]
    OT -->|"write"| W["sto_write(file_name, file_path, content, collection_name)"]
    OT -->|"retrieve"| R["sto_retrieve(collection_name, query_text, k, keywords)"]
    OT -->|"rollback"| RB["sto_rollback(file_path, n, time)"]
    OT -->|"share"| S["sto_share(file_path, collection_name)"]
    OT -->|"unknown"| E["error string"]
```

Parameters for each operation are extracted from `agent_request.query.params`. All exceptions are caught and returned as error strings so that the caller always receives a normalizable result.

Sources: [aios/storage/filesystem/lsfs.py:189-266]()

---

## Vector Database Backend

The `get_vector_db(mount_dir)` factory function selects the vector DB implementation at startup based on the `VECTOR_DB_BACKEND` environment variable or configuration file.

| Backend value | Class instantiated |
|---|---|
| `"qdrant"` | `QdrantDB` |
| anything else | `ChromaDB` |

Both classes expose the same interface used by LSFS for adding, deleting, and semantically retrieving documents.

Sources: [aios/storage/filesystem/vector_db.py:10-296]()

---

## End-to-End Request Flow

**Sequence diagram: agent storage request lifecycle**

```mermaid
sequenceDiagram
    participant Agent
    participant KernelQueue as "StorageRequestQueue"
    participant Scheduler
    participant SM as "StorageManager.address_request()"
    participant LSFS as "LSFS.address_request()"
    participant VDB as "ChromaDB / QdrantDB"
    participant Redis

    Agent->>KernelQueue: POST /query (StorageSyscall)
    Scheduler->>KernelQueue: poll getMessage()
    Scheduler->>SM: address_request(agent_request)
    SM->>LSFS: address_request(agent_request)
    LSFS->>LSFS: "parse operation_type"
    alt "retrieve"
        LSFS->>VDB: retrieve(collection, query_text, k)
        VDB-->>LSFS: list of results
    else "write"
        LSFS->>LSFS: "acquire file_lock"
        LSFS->>LSFS: "open(file_path, 'w')"
        LSFS-->>LSFS: "release file_lock"
    else "rollback"
        LSFS->>Redis: lrange(file_hash, 0, limit)
        Redis-->>LSFS: version list
        LSFS->>LSFS: restore_version(file_path, n)
    end
    LSFS-->>SM: raw result (str/dict/list/None)
    SM->>SM: "normalize to result_str"
    SM-->>Scheduler: StorageResponse(response_message, finished=True)
    Scheduler-->>Agent: response
```

Sources: [aios/storage/storage.py:20-41](), [aios/storage/filesystem/lsfs.py:189-382]()

---

## File Locking

LSFS uses per-file `threading.Lock` objects to prevent concurrent write corruption. The `file_locks` dict maps file paths to lock instances; `locks_lock` is a meta-lock that serializes mutations of this dict.

- `get_file_lock(file_path)` returns (creating if needed) a `threading.Lock` for a given path.
- `sto_write` and `sto_share` both call `lock.acquire(timeout=10)` before touching the file, and release in a `finally` block.

Sources: [aios/storage/filesystem/lsfs.py:66-83](), [aios/storage/filesystem/lsfs.py:312-330]()

---

## File Change Observer

`FileChangeHandler` reacts to filesystem events under `root_dir`. On `"modified"` or `"created"` events, it reads file content, updates the vector database index, and pushes a version record to Redis. On `"deleted"` events, it removes the document from the index.

Sources: [aios/storage/filesystem/lsfs.py:18-33](), [aios/storage/filesystem/lsfs.py:85-143]()

---

## StorageResponse Contract

The `StorageResponse` type is imported from `cerebrum.storage.apis` [aios/storage/storage.py:9](). Every call through `StorageManager.address_request()` produces exactly one `StorageResponse` with:

- `response_message`: a non-empty string (guaranteed by normalization) [aios/storage/storage.py:39]().
- `finished`: always `True` [aios/storage/storage.py:40]().

This mirrors the contract used by the memory and LLM managers and lets the scheduler handle all resource manager responses uniformly.

Sources: [aios/storage/storage.py:9](), [aios/storage/storage.py:38-41]()

---

## Configuration

Storage configuration is read from the global `config` object. Relevant settings include `vector_db_backend` and backend-specific parameters like `qdrant_host` or `qdrant_port`. Redis connection is always attempted on `localhost:6379`.

For full configuration details, see [Configuration System](#4.1).

Sources: [aios/storage/filesystem/vector_db.py:184-193](), [aios/storage/filesystem/lsfs.py:39-58]()

---

# Page: LSFS Architecture

# LSFS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



## Purpose and Scope

This document provides a deep dive into the **LSFS (Local Semantic File System)** architecture, covering its internal implementation, component interactions, and integration patterns. LSFS is a versioned, semantically-searchable file system that combines traditional file operations with vector database search capabilities and automatic version control.

For information about LSFS file operations and usage from an agent perspective, see [File Operations](#3.3.2). For general storage management concepts, see [Storage Management](#3.3).

**Sources**: [aios/storage/filesystem/lsfs.py:1-468]()

---

## System Overview

LSFS augments a traditional file system with three key capabilities:

1. **Automatic Version Control**: Every file modification is tracked in Redis with up to 20 historical versions [aios/storage/filesystem/lsfs.py:38]().
2. **Semantic Search**: File contents are indexed in a vector database (ChromaDB or QdrantDB) for content-based retrieval [aios/storage/filesystem/lsfs.py:40]().
3. **Real-time Monitoring**: Watchdog observers automatically detect and process file system changes [aios/storage/filesystem/lsfs.py:61-64]().

### LSFS Core Architecture

```mermaid
graph TB
    subgraph "LSFS Core [lsfs.py:34]"
        LSFS["LSFS Class"]
        FileOps["File Operations<br/>mount, create, write,<br/>retrieve, rollback, share"]
        AddrReq["address_request()<br/>Request Router"]
    end
    
    subgraph "Monitoring Layer"
        Observer["Watchdog Observer<br/>[lsfs.py:61-64]"]
        EventHandler["FileChangeHandler<br/>[lsfs.py:18-32]"]
    end
    
    subgraph "Storage Backends"
        Redis["Redis Client<br/>localhost:6379<br/>[lsfs.py:43-58]"]
        VectorDB["Vector DB<br/>get_vector_db()<br/>[lsfs.py:40]"]
        FileSystem["File System<br/>root_dir"]
    end
    
    subgraph "Concurrency Control"
        FileLocks["file_locks dict<br/>[lsfs.py:67]"]
        LocksLock["locks_lock<br/>Meta-lock<br/>[lsfs.py:68]"]
    end
    
    LSFS --> FileOps
    LSFS --> AddrReq
    LSFS --> Observer
    LSFS --> Redis
    LSFS --> VectorDB
    LSFS --> FileLocks
    
    Observer --> EventHandler
    EventHandler -->|"on_modified<br/>on_created<br/>on_deleted"| LSFS
    
    FileOps --> FileSystem
    FileOps --> FileLocks
    FileOps --> Redis
    FileOps --> VectorDB
    
    FileLocks --> LocksLock
    
    style LSFS fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Redis fill:#f9f9f9,stroke:#333,stroke-width:2px
    style VectorDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [aios/storage/filesystem/lsfs.py:34-75]()

---

## Initialization and Configuration

The `LSFS` class is initialized by the `StorageManager` with three primary parameters:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `root_dir` | `str` | Required | Base directory for file operations |
| `use_vector_db` | `bool` | `True` | Enable/disable semantic search |
| `max_versions` | `int` | `20` | Maximum versions to retain per file |

### Initialization Sequence

```mermaid
sequenceDiagram
    participant SM as StorageManager
    participant LSFS as LSFS.__init__
    participant VDB as get_vector_db()
    participant Redis as Redis Client
    participant WD as Watchdog Observer
    
    SM->>LSFS: __init__(root_dir, use_vector_db, max_versions)
    LSFS->>LSFS: self.root_dir = root_dir
    LSFS->>VDB: get_vector_db(mount_dir=root_dir)
    VDB-->>LSFS: ChromaDB or QdrantDB instance
    
    LSFS->>Redis: redis.Redis(localhost:6379)
    Redis->>Redis: ping()
    
    alt Redis Connection Successful
        Redis-->>LSFS: self.use_redis = True
    else Redis Connection Failed
        Redis-->>LSFS: self.use_redis = False
    end
    
    LSFS->>WD: Observer()
    LSFS->>WD: schedule(FileChangeHandler, root_dir, recursive=True)
    LSFS->>WD: start()
    
    LSFS->>LSFS: Initialize file_locks dict and locks_lock
    LSFS-->>SM: LSFS instance ready
```

**Sources**: [aios/storage/filesystem/lsfs.py:35-69](), [aios/storage/storage.py:12-18]()

---

## File Monitoring with Watchdog

LSFS uses the Watchdog library to automatically detect file system changes and trigger version control and indexing updates.

### FileChangeHandler Implementation

The `FileChangeHandler` extends `FileSystemEventHandler` and routes events to LSFS:

```mermaid
graph LR
    subgraph "File System Events"
        Created["File Created"]
        Modified["File Modified"]
        Deleted["File Deleted"]
    end
    
    subgraph "FileChangeHandler [lsfs.py:18-32]"
        OnCreated["on_created(event)"]
        OnModified["on_modified(event)"]
        OnDeleted["on_deleted(event)"]
    end
    
    subgraph "LSFS Processing"
        HandleChange["handle_file_change()<br/>[lsfs.py:85-143]"]
    end
    
    Created --> OnCreated
    Modified --> OnModified
    Deleted --> OnDeleted
    
    OnCreated -->|"'created'"| HandleChange
    OnModified -->|"'modified'"| HandleChange
    OnDeleted -->|"'deleted'"| HandleChange
    
    style HandleChange fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Event Processing Flow

When a file change is detected:

1. **Acquire Lock**: [aios/storage/filesystem/lsfs.py:87-89]() - Obtain file-specific lock with 5-second timeout.
2. **Generate Hash**: [aios/storage/filesystem/lsfs.py:92]() - Create SHA256 hash of file path via `get_file_hash` [aios/storage/filesystem/lsfs.py:76-77]().
3. **Process Change**:
   - **Created/Modified**: [aios/storage/filesystem/lsfs.py:94-123]()
     - Read file content.
     - Update vector DB with content using `self.vector_db.update_document` [aios/storage/filesystem/lsfs.py:100]().
     - Store version in Redis with timestamp and hash [aios/storage/filesystem/lsfs.py:103-118]().
     - Trim to `max_versions` using `ltrim` [aios/storage/filesystem/lsfs.py:121-122]().
   - **Deleted**: [aios/storage/filesystem/lsfs.py:124-136]()
     - Remove from vector DB using `self.vector_db.delete_document` [aios/storage/filesystem/lsfs.py:127]().
     - Add deletion record to Redis [aios/storage/filesystem/lsfs.py:132-136]().
4. **Release Lock**: [aios/storage/filesystem/lsfs.py:139]() - Always released in `finally` block.

**Sources**: [aios/storage/filesystem/lsfs.py:18-143]()

---

## Version Control with Redis

LSFS maintains a complete version history for each file using Redis lists. Each version is stored as a JSON object.

### Version Data Structure

Each version entry contains:

```python
{
    'content': str,          # Full file content
    'timestamp': str,        # ISO format datetime
    'hash': str,             # SHA256 of file path
    'change_type': str       # 'created', 'modified', or 'deleted'
}
```

### Redis Key Schema

| Key Pattern | Type | Purpose |
|-------------|------|---------|
| `{file_hash}` | List | Version history for a file (LPUSH/LRANGE) [aios/storage/filesystem/lsfs.py:113-118]() |
| `share:link:{file_hash}` | Hash | Share link metadata (HSET/HGETALL) [aios/storage/filesystem/lsfs.py:392-423]() |

### Version Storage Mechanism

```mermaid
graph TD
    FileChange["File Change Detected"]
    CreateVersion["Create version_info dict<br/>[lsfs.py:105-110]"]
    GetHash["file_hash = sha256(file_path)<br/>[lsfs.py:92]"]
    GetVersions["LRANGE versions_key 0 -1<br/>[lsfs.py:114]"]
    PushVersion["LPUSH versions_key version_info<br/>[lsfs.py:118]"]
    TrimVersions["LTRIM versions_key 0 max_versions-1<br/>[lsfs.py:122]"]
    
    FileChange --> GetHash
    GetHash --> CreateVersion
    CreateVersion --> GetVersions
    GetVersions --> PushVersion
    PushVersion --> TrimVersions
    
    style GetHash fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PushVersion fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Version Retrieval and Rollback

**get_file_history()** [aios/storage/filesystem/lsfs.py:145-154]():
- Retrieves up to `limit` versions from Redis using `lrange`.
- Returns list of version objects ordered by recency.

**restore_version()** [aios/storage/filesystem/lsfs.py:156-187]():
- Retrieves specified version by index (0 = most recent) using `lindex`.
- Writes content back to file system [aios/storage/filesystem/lsfs.py:176-177]().

**sto_rollback()** [aios/storage/filesystem/lsfs.py:341-382]():
- Supports two modes:
  - **By version count**: Rollback `n` versions.
  - **By timestamp**: Find closest version to specified time.
- Returns success/failure message.

**Sources**: [aios/storage/filesystem/lsfs.py:85-187](), [aios/storage/filesystem/lsfs.py:341-382]()

---

## Semantic Search with Vector Databases

LSFS supports pluggable vector database backends for semantic file retrieval.

### Vector Database Selection

The backend is determined by the `VECTOR_DB_BACKEND` environment variable or `vector_db_backend` config key in `vector_db.py`:

```mermaid
graph TD
    Config["VECTOR_DB_BACKEND env var<br/>or storage.vector_db_backend"]
    GetVectorDB["get_vector_db()<br/>[vector_db.py:291-296]"]
    
    Config --> GetVectorDB
    
    GetVectorDB -->|"'chroma' or default"| ChromaDB["ChromaDB Instance<br/>[vector_db.py:10-182]"]
    GetVectorDB -->|"'qdrant'"| QdrantDB["QdrantDB Instance<br/>[vector_db.py:184-289]"]
    
    ChromaDB --> PersistClient["chromadb.PersistentClient<br/>mount_dir"]
    QdrantDB --> QdrantClient["QdrantClient<br/>host, port, api_key"]
    
    style GetVectorDB fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Document Indexing Process

When files are created or modified:

1. **ChromaDB** [aios/storage/filesystem/vector_db.py:56-90]():
   - Generate MD5 hash of file path as document ID [aios/storage/filesystem/vector_db.py:63]().
   - Store content as document with metadata (file_path, file_name, last_modified).
   - Update existing document or add new one based on ID existence [aios/storage/filesystem/vector_db.py:73-84]().

2. **QdrantDB** [aios/storage/filesystem/vector_db.py:218-240]():
   - Generate UUIDv5 from file path hash for deterministic point ID.
   - Upload document with embedding model (default: `sentence-transformers/all-MiniLM-L6-v2`) [aios/storage/filesystem/vector_db.py:193]().
   - Store payload with file metadata and content summary.

### Retrieval Operation

**sto_retrieve()** [aios/storage/filesystem/lsfs.py:332-339]() provides semantic search:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `collection_name` | `str` | Required | Agent-specific collection |
| `query_text` | `str` | Required | Natural language query |
| `k` | `str` | `"3"` | Number of results |
| `keywords` | `str` | `None` | Additional filter keywords |

The retrieval flow:

```mermaid
sequenceDiagram
    participant Agent as Agent Request
    participant LSFS as sto_retrieve()
    participant VDB as Vector DB
    
    Agent->>LSFS: query_text, k, keywords
    LSFS->>LSFS: Get or create collection
    
    alt keywords provided
        LSFS->>LSFS: Append keywords to query_text
    end
    
    LSFS->>VDB: retrieve(collection, query_text, k)
    
    alt ChromaDB
        VDB->>VDB: collection.query(query_texts, n_results)
    else QdrantDB
        VDB->>VDB: query_points(query, limit)
    end
    
    VDB-->>LSFS: Results with metadata
    LSFS->>LSFS: Format as organized_results
    LSFS-->>Agent: List of {document_summary, metadata}
```

**Sources**: [aios/storage/filesystem/lsfs.py:332-339](), [aios/storage/filesystem/vector_db.py:10-296]()

---

## File Operations

LSFS exposes seven primary operations through the `address_request()` method [aios/storage/filesystem/lsfs.py:189-266]():

| Operation | Parameters | Implementation | Purpose |
|-----------|-----------|----------------|---------|
| `mount` | `root` | [aios/storage/filesystem/lsfs.py:300-310]() | Initialize vector DB for directory tree |
| `create_file` | `file_path` | [aios/storage/filesystem/lsfs.py:268-283]() | Create empty file and index in vector DB |
| `create_dir` | `dir_path`, `dir_name` | [aios/storage/filesystem/lsfs.py:285-298]() | Create directory |
| `write` | `file_name`, `file_path`, `content` | [aios/storage/filesystem/lsfs.py:312-330]() | Write content with lock management |
| `retrieve` | `query_text`, `k`, `keywords` | [aios/storage/filesystem/lsfs.py:332-339]() | Semantic search in collection |
| `rollback` | `file_path`, `n`, `time` | [aios/storage/filesystem/lsfs.py:341-382]() | Restore previous version |
| `share` | `file_path` | [aios/storage/filesystem/lsfs.py:440-467]() | Generate public share link |

### Request Routing

```mermaid
graph TD
    AgentReq["agent_request<br/>(StorageQuery)"]
    AddrReq["address_request()<br/>[lsfs.py:189]"]
    GetOp["operation_type from query"]
    
    AgentReq --> AddrReq
    AddrReq --> GetOp
    
    GetOp -->|"'mount'"| Mount["sto_mount()"]
    GetOp -->|"'create_file'"| CreateFile["sto_create_file()"]
    GetOp -->|"'create_dir'"| CreateDir["sto_create_directory()"]
    GetOp -->|"'write'"| Write["sto_write()"]
    GetOp -->|"'retrieve'"| Retrieve["sto_retrieve()"]
    GetOp -->|"'rollback'"| Rollback["sto_rollback()"]
    GetOp -->|"'share'"| Share["sto_share()"]
    
    style AddrReq fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [aios/storage/filesystem/lsfs.py:189-266]()

---

## Concurrency Control

LSFS implements fine-grained locking to prevent race conditions during concurrent file operations.

### Lock Management Architecture

```mermaid
graph TB
    subgraph "Lock Hierarchy"
        LocksLock["locks_lock<br/>threading.Lock()<br/>[lsfs.py:68]"]
        FileLocks["file_locks dict<br/>[lsfs.py:67]"]
    end
    
    subgraph "Lock Acquisition"
        GetLock["get_file_lock(file_path)<br/>[lsfs.py:79-83]"]
        CreateLock["Create new lock if needed"]
        ReturnLock["Return lock for file"]
    end
    
    subgraph "Protected Operations"
        Write["sto_write()<br/>[lsfs.py:312-330]"]
        Share["sto_share()<br/>[lsfs.py:440-467]"]
        HandleChange["handle_file_change()<br/>[lsfs.py:85-143]"]
    end
    
    GetLock --> LocksLock
    LocksLock --> FileLocks
    FileLocks --> CreateLock
    CreateLock --> ReturnLock
    
    Write --> GetLock
    Share --> GetLock
    HandleChange --> GetLock
    
    style LocksLock fill:#f9f9f9,stroke:#333,stroke-width:2px
    style GetLock fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Lock Usage Pattern

All file-modifying operations follow this pattern:

```mermaid
sequenceDiagram
    participant Op as File Operation
    participant GL as get_file_lock()
    participant Lock as File Lock
    
    Op->>GL: file_path
    GL->>GL: Acquire locks_lock (meta-lock)
    
    alt Lock exists for file
        GL-->>Op: Existing lock
    else Lock doesn't exist
        GL->>GL: Create new threading.Lock()
        GL->>GL: Store in file_locks dict
        GL-->>Op: New lock
    end
    
    GL->>GL: Release locks_lock
    
    Op->>Lock: acquire(timeout=5 or 10)
    
    alt Lock acquired
        Lock-->>Op: True
        Op->>Op: Perform operation
        Op->>Lock: release() in finally block
    else Timeout
        Lock-->>Op: False
        Op->>Op: Return timeout error
    end
```

**Timeout values**:
- **handle_file_change**: 5 seconds [aios/storage/filesystem/lsfs.py:89]().
- **sto_write**: 10 seconds [aios/storage/filesystem/lsfs.py:319]().
- **sto_share**: 10 seconds [aios/storage/filesystem/lsfs.py:444]().

**Sources**: [aios/storage/filesystem/lsfs.py:66-84](), [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Share Link Generation

LSFS provides public file sharing via the `sto_share()` operation, using transfer.sh as the file hosting service.

### Share Link Architecture

```mermaid
graph TD
    Share["sto_share(file_path)"]
    GenLink["generate_share_link()<br/>[lsfs.py:384-438]"]
    CheckRedis["Check Redis for existing link"]
    
    Share --> GenLink
    GenLink --> CheckRedis
    
    CheckRedis -->|"Valid link exists"| ReturnExisting["Return existing share_link"]
    CheckRedis -->|"No valid link"| Upload["Upload to transfer.sh"]
    
    Upload --> TransferSH["PUT https://transfer.sh/{file_hash}<br/>[lsfs.py:408-413]"]
    TransferSH --> StoreRedis["Store in Redis<br/>share:link:{file_hash}<br/>[lsfs.py:423-432]"]
    StoreRedis --> SetExpiry["Set 7-day TTL"]
    SetExpiry --> ReturnNew["Return new share_link"]
    
    style GenLink fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TransferSH fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Share Metadata Structure

Redis stores share information as a hash with the following fields [aios/storage/filesystem/lsfs.py:423-430]():

| Field | Type | Purpose |
|-------|------|---------|
| `file_path` | `str` | Original file path |
| `share_link` | `str` | Public URL from transfer.sh |
| `created_at` | `str` | ISO timestamp of link creation |
| `expires_at` | `str` | ISO timestamp of expiration (created_at + 7 days) |
| `file_hash` | `str` | SHA256 hash of file path |

The Redis key expires automatically after 7 days (604,800 seconds) [aios/storage/filesystem/lsfs.py:432]().

**Sources**: [aios/storage/filesystem/lsfs.py:384-467]()

---

## Terminal Integration Example

The AIOS Terminal [scripts/run_terminal.py]() demonstrates LSFS usage for natural language file operations.

### Terminal Workflow

```mermaid
sequenceDiagram
    participant User as User
    participant Term as AIOSTerminal
    participant Mount as mount() API
    participant LLMOp as llm_operate_file()
    participant LSFS as LSFS Backend
    
    User->>Term: Start terminal
    Term->>User: Prompt for mount directory
    User->>Term: Specify root_dir (or use default)
    Term->>Mount: mount(agent_name="terminal", root_dir)
    Mount->>LSFS: sto_mount(collection_name="terminal", root_dir)
    LSFS->>LSFS: Build vector database from directory
    LSFS-->>Term: "File system mounted successfully"
    
    loop Command Loop
        User->>Term: Natural language command
        Term->>LLMOp: llm_operate_file(agent_name="terminal", messages)
        LLMOp->>LLMOp: Parse command to StorageQuery
        LLMOp->>LSFS: Execute operation (create/write/retrieve/etc)
        LSFS-->>LLMOp: Operation result
        LLMOp-->>Term: Response message
        Term->>User: Display formatted output
    end
```

Example natural language commands handled by LSFS:
- "Create a file called notes.txt"
- "Write 'Hello World' to notes.txt"
- "Find files about machine learning"
- "Roll back config.yaml to the version from yesterday"
- "Share my presentation.pdf"

**Sources**: [scripts/run_terminal.py:88-145](), [scripts/run_terminal.py:181-205]()

---

# Page: File Operations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/storage/storage.py](aios/storage/storage.py)
- [scripts/run_litellm.py](scripts/run_litellm.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)
- [tests/modules/agent_load/agent_load_api_test.py](tests/modules/agent_load/agent_load_api_test.py)
- [tests/modules/llm/llm_api_test.py](tests/modules/llm/llm_api_test.py)
- [tests/modules/storage/storage_api_test.py](tests/modules/storage/storage_api_test.py)

</details>



This page is a reference for all file operations exposed by the `LSFS` (Local Semantic File System) class in `aios/storage/filesystem/lsfs.py`. It covers the operation type strings used to invoke each function, their parameters, and their return values. For an architectural overview of LSFS internals — the watchdog observer, Redis version history, and vector DB indexing — see page [3.3.1](). For the `StorageManager` class that wraps LSFS and normalizes responses, see page [3.3]().

---

## Dispatch Model

All storage syscalls arrive at `LSFS.address_request` [aios/storage/filesystem/lsfs.py:189-266](), which reads `agent_request.query.operation_type` and routes to the appropriate method. The `StorageManager.address_request` wrapper [aios/storage/storage.py:20-41]() then normalizes the raw return value into a `StorageResponse` object.

**Operation dispatch table:**

| `operation_type` string | Dispatched method | Requires Redis | Requires Vector DB |
|---|---|---|---|
| `"mount"` | `sto_mount` | No | Yes |
| `"create_file"` | `sto_create_file` | No | Optional |
| `"create_dir"` | `sto_create_directory` | No | No |
| `"write"` | `sto_write` | No | No |
| `"retrieve"` | `sto_retrieve` | No | Yes |
| `"rollback"` | `sto_rollback` | Yes | No |
| `"share"` | `sto_share` | Yes | No |

Sources: [aios/storage/filesystem/lsfs.py:189-266](), [aios/storage/storage.py:20-41]()

---

**Operation dispatch flow:**

Title: LSFS Request Dispatch Flow
```mermaid
flowchart TD
    A["StorageSyscall\nagent_request"] --> B["StorageManager\n.address_request()"]
    B --> C["LSFS\n.address_request()"]
    C --> D{"operation_type"}
    D -- "mount" --> E["sto_mount()"]
    D -- "create_file" --> F["sto_create_file()"]
    D -- "create_dir" --> G["sto_create_directory()"]
    D -- "write" --> H["sto_write()"]
    D -- "retrieve" --> I["sto_retrieve()"]
    D -- "rollback" --> J["sto_rollback()"]
    D -- "share" --> K["sto_share()"]
    D -- "other" --> L["error string"]
    E & F & G & H & I & J & K & L --> M["result (str | list | dict)"]
    M --> N["StorageManager\nnormalize to str"]
    N --> O["StorageResponse\n(response_message, finished=True)"]
```

Sources: [aios/storage/filesystem/lsfs.py:189-266](), [aios/storage/storage.py:20-41]()

---

**Code entity map — method to dispatch key:**

Title: Syscall Key to Method Mapping
```mermaid
flowchart LR
    subgraph "LSFS methods (lsfs.py)"
        M1["sto_mount()"]
        M2["sto_create_file()"]
        M3["sto_create_directory()"]
        M4["sto_write()"]
        M5["sto_retrieve()"]
        M6["sto_rollback()"]
        M7["sto_share()"]
    end
    subgraph "operation_type string keys"
        K1["\"mount\""]
        K2["\"create_file\""]
        K3["\"create_dir\""]
        K4["\"write\""]
        K5["\"retrieve\""]
        K6["\"rollback\""]
        K7["\"share\""]
    end
    K1 --> M1
    K2 --> M2
    K3 --> M3
    K4 --> M4
    K5 --> M5
    K6 --> M6
    K7 --> M7
```

Sources: [aios/storage/filesystem/lsfs.py:189-266]()

---

## Parameter Extraction

Parameters for each operation are read from `agent_request.query.params`, a plain dictionary. The table below lists the param keys consumed by `address_request` for each operation type.

| `operation_type` | Param keys read | Notes |
|---|---|---|
| `"mount"` | `root` | Defaults to `self.root_dir` |
| `"create_file"` | `file_path` | Absolute or relative path |
| `"create_dir"` | `dir_path`, `dir_name` | Both may be provided |
| `"write"` | `file_name`, `file_path`, `content` | `file_path` takes precedence |
| `"retrieve"` | `query_text`, `k`, `keywords` | `k` defaults to `"3"` |
| `"rollback"` | `file_path`, `n`, `time` | `n` defaults to `"1"` |
| `"share"` | `file_path` | |

The `collection_name` for all operations is taken from `agent_request.agent_name` [aios/storage/filesystem/lsfs.py:190]().

Sources: [aios/storage/filesystem/lsfs.py:199-265]()

---

## Individual Operation Reference

### `sto_mount`

[aios/storage/filesystem/lsfs.py:300-310]()

Registers a directory with the vector database so its files can be semantically retrieved. It calls `vector_db.add_or_get_collection(collection_name)` to ensure the agent's collection exists, then `vector_db.build_database(root_dir)` to index all files under `root_dir`.

| Parameter | Type | Description |
|---|---|---|
| `collection_name` | `str` | The agent name, used as the vector DB collection identifier |
| `root_dir` | `str` | Filesystem path to mount and index |

**Returns:** A success string, e.g. `"File system mounted successfully for agent: <collection_name>"`, or an error string.

> **Note:** `build_database` skips files ending in `.DS_Store`, `.bin`, and `chroma.sqlite3` [aios/storage/filesystem/vector_db.py:39-40](). For ChromaDB it also short-circuits if `.bin` files are found, assuming the DB is already mounted [aios/storage/filesystem/vector_db.py:31-35]().

Sources: [aios/storage/filesystem/lsfs.py:300-310](), [aios/storage/filesystem/vector_db.py:28-54]()

---

### `sto_create_file`

[aios/storage/filesystem/lsfs.py:268-283]()

Creates an empty file on disk if it does not already exist. Optionally registers the new empty file in the vector database.

| Parameter | Type | Description |
|---|---|---|
| `file_name` | `str` | Filename used to construct path if `file_path` is `None` |
| `file_path` | `str` | Absolute path for the file; overrides `file_name` if provided |
| `collection_name` | `str` | Vector DB collection; defaults to `None` |

**Path resolution:** If `file_path` is `None`, the path is constructed as `os.path.join(self.root_dir, file_name)` [aios/storage/filesystem/lsfs.py:270]().

**Returns:**
- `"File has been created successfully at: <file_path>"` — file was new
- `"File already exists at: <file_path>"` — file already present
- `"Error creating file: <message>"` — on exception

Sources: [aios/storage/filesystem/lsfs.py:268-283]()

---

### `sto_create_directory`

[aios/storage/filesystem/lsfs.py:285-298]()

Creates a directory and all intermediate directories (`os.makedirs`) if the path does not exist.

| Parameter | Type | Description |
|---|---|---|
| `dir_name` | `str` | Directory name; used to build path if `dir_path` is `None` |
| `dir_path` | `str` | Absolute path; overrides `dir_name` if provided |
| `collection_name` | `str` | Unused in current implementation |

**Returns:**
- `"Directory has been created successfully at: <dir_path>"`
- `"Directory already exists at: <dir_path>"`
- `"Error creating directory: <message>"`

Sources: [aios/storage/filesystem/lsfs.py:285-298]()

---

### `sto_write`

[aios/storage/filesystem/lsfs.py:312-330]()

Writes a string to a file using a per-file `threading.Lock` to prevent concurrent write races.

| Parameter | Type | Description |
|---|---|---|
| `file_name` | `str` | Used to build path if `file_path` is `None` |
| `file_path` | `str` | Absolute path to the target file |
| `content` | `str` | String content to write (overwrites existing content) |
| `collection_name` | `str` | Currently unused in the write path |

**Lock behavior:** The method calls `self.get_file_lock(file_path)` [aios/storage/filesystem/lsfs.py:316]() which maintains a `dict` of per-path `threading.Lock` objects under a meta-lock (`self.locks_lock`) [aios/storage/filesystem/lsfs.py:79-83](). The lock acquisition has a 10-second timeout to prevent deadlocks [aios/storage/filesystem/lsfs.py:318]().

**Returns:**
- `"Content has been written to file: <file_path>"` — success
- `"Timeout waiting for lock on <file_path>"` — lock not acquired within 10 s
- `"Error writing to file: <message>"` — on exception

> **Important:** The write operation opens the file in `'w'` mode, which **truncates** the existing content [aios/storage/filesystem/lsfs.py:321](). There is no append mode.

Sources: [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:79-83]()

---

### `sto_retrieve`

[aios/storage/filesystem/lsfs.py:332-339]()

Performs a semantic similarity search against the vector database for the agent's collection.

| Parameter | Type | Description |
|---|---|---|
| `collection_name` | `str` | Vector DB collection to search (agent name) |
| `query_text` | `str` | The natural language query |
| `k` | `str` | Number of results to return; parsed as `int`; defaults to `"3"` |
| `keywords` | `str` | Optional; appended to `query_text` before search |

**Returns:** A `list` of result dicts. Each dict contains:

| Key | Description |
|---|---|
| `document_summary` | Up to 2000 characters of the matching document |
| `metadata` | Dict with `file_path`, `file_name`, `last_modified` |

Returns `[]` on error or when no documents match.

After returning from `LSFS`, `StorageManager.address_request` [aios/storage/storage.py:23-30]() converts an empty list to `"No documents found"` and a non-empty list to a JSON string.

Sources: [aios/storage/filesystem/lsfs.py:332-339](), [aios/storage/filesystem/vector_db.py:109-138](), [aios/storage/storage.py:23-30]()

---

### `sto_rollback`

[aios/storage/filesystem/lsfs.py:341-382]()

Restores a file to a previous version stored in Redis. Requires `self.use_redis = True` (set during `__init__` if the Redis ping succeeds [aios/storage/filesystem/lsfs.py:51-58]()).

| Parameter | Type | Description |
|---|---|---|
| `file_path` | `str` | Absolute path to the file to restore |
| `n` | `int` | Version index offset to roll back to; defaults to `1` |
| `time` | `str` | ISO-8601 datetime string; if provided, rolls back to the version closest to this time |

**Version lookup:**
- If `time` is provided: iterates all stored versions, computes `abs((version_time - target_time).total_seconds())`, picks the closest match [aios/storage/filesystem/lsfs.py:355-364]().
- If `time` is `None`: uses `n` directly as the Redis list index passed to `restore_version` [aios/storage/filesystem/lsfs.py:372]().

`restore_version` [aios/storage/filesystem/lsfs.py:156-187]() fetches `version_data` from Redis with `lindex(versions_key, version_index)`, writes `version_info['content']` back to disk.

**Returns:**
- `"Successfully rolled back the file: <file_path> to its previous <n> version"`
- `"Failed to roll back the file: <file_path> to its previous <n> version"`
- `"Redis is not enabled. Please make sure the redis server has been installed and running."` — when Redis is unavailable
- `"Error rolling back file: <message>"`

**Version key:** The Redis list key is derived from the file path hash `self.get_file_hash(file_path)` [aios/storage/filesystem/lsfs.py:150](). Each entry in the list is a JSON object with `content`, `timestamp`, `hash`, and `change_type` fields. The list is capped at `max_versions` (default 20) [aios/storage/filesystem/lsfs.py:121-122]().

Title: Rollback Operation Sequence
```mermaid
sequenceDiagram
    participant "Agent" as agent
    participant "sto_rollback()" as rollback
    participant "Redis" as redis
    participant "Filesystem" as fs
    agent ->> rollback: "file_path, n, time"
    rollback ->> redis: "lrange(sha256(file_path), 0, max)"
    redis -->> rollback: "[{content, timestamp, ...}, ...]"
    rollback ->> rollback: "select version index"
    rollback ->> redis: "lindex(sha256(file_path), version_index)"
    redis -->> rollback: "version_info JSON"
    rollback ->> fs: "open(file_path, 'w').write(content)"
    rollback -->> agent: "success/failure string"
```

Sources: [aios/storage/filesystem/lsfs.py:341-382](), [aios/storage/filesystem/lsfs.py:156-187](), [aios/storage/filesystem/lsfs.py:85-143]()

---

### `sto_share`

[aios/storage/filesystem/lsfs.py:440-467]()

Generates a publicly accessible URL for a file. Uses a per-file lock (10-second timeout) to safely read the file during link generation.

| Parameter | Type | Description |
|---|---|---|
| `file_path` | `str` | Absolute path to the file to share |
| `collection_name` | `str` | Unused in share logic |

**Internally calls `generate_share_link`** [aios/storage/filesystem/lsfs.py:384-438](), which:

1. Checks Redis for an existing unexpired share link using key `share:link:<sha256_hash>` [aios/storage/filesystem/lsfs.py:396]().
2. If valid link exists and `expires_at` is in the future, returns the cached link.
3. Otherwise, uploads the file to `https://transfer.sh/<file_hash>` via `requests.put` with a `Max-Days: 7` header [aios/storage/filesystem/lsfs.py:416-422]().
4. Stores the new link in Redis with a 7-day TTL (`expire(share_key, 604800)`) [aios/storage/filesystem/lsfs.py:432]().

**Returns:** On success, a dict:

```
{
  "file_name":     "<basename>",
  "file_path":     "<file_path>",
  "share_link":    "<transfer.sh URL>",
  "expires_in":    "7 days",
  "last_modified": "<ISO datetime>"
}
```

On error: `{"error": "<message>"}`.

> Requires Redis for link caching. Returns `"Redis is not enabled..."` if Redis is unavailable [aios/storage/filesystem/lsfs.py:443]().

Sources: [aios/storage/filesystem/lsfs.py:384-438](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Thread Safety

`sto_write` and `sto_share` both use `get_file_lock` [aios/storage/filesystem/lsfs.py:79-83]() to obtain a per-path `threading.Lock`. The lock dictionary itself is protected by a separate meta-lock (`self.locks_lock`) [aios/storage/filesystem/lsfs.py:68]().

Title: Thread Locking Hierarchy
```mermaid
flowchart TD
    subgraph "LSFS instance"
        L["locks_lock\n(meta threading.Lock)"]
        D["file_locks\n{file_path -> threading.Lock}"]
    end
    W["sto_write()"] -- "get_file_lock(file_path)" --> L
    S["sto_share()"] -- "get_file_lock(file_path)" --> L
    H["handle_file_change()"] -- "get_file_lock(file_path)" --> L
    L -- "acquire/release" --> D
    D -- "per-path Lock" --> FS["Filesystem write"]
```

Sources: [aios/storage/filesystem/lsfs.py:66-68](), [aios/storage/filesystem/lsfs.py:79-83](), [aios/storage/filesystem/lsfs.py:312-330](), [aios/storage/filesystem/lsfs.py:440-467]()

---

## Response Normalization

`StorageManager.address_request` [aios/storage/storage.py:20-41]() normalizes all raw LSFS return values before wrapping them in `StorageResponse`:

| Raw return value | Normalized string |
|---|---|
| `dict` or `list` | `json.dumps(result)` |
| Empty `list` or `tuple` | `"No documents found"` |
| `None` | `"Operation completed with no result"` |
| Empty string `""` | `"Operation completed with empty result"` |
| Any other value | `str(result)` |

The final `StorageResponse` always has `finished=True` [aios/storage/storage.py:40]().

Sources: [aios/storage/storage.py:20-41]()

---

## Vector DB Backend Note

The `sto_retrieve` and `sto_mount` operations depend on the configured vector DB backend. `get_vector_db` [aios/storage/filesystem/vector_db.py:291-296]() selects between `ChromaDB` and `QdrantDB` based on the `VECTOR_DB_BACKEND` environment variable or `vector_db_backend` config key. Both backends implement the same `add_or_get_collection`, `build_database`, `update_document`, `delete_document`, and `retrieve` interface. For details on the vector DB backends, see page [3.3.1]().

Sources: [aios/storage/filesystem/vector_db.py:291-296]()

---

# Page: Tool Management

# Tool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/llm_core/utils.py](aios/llm_core/utils.py)
- [aios/tool/__init__.py](aios/tool/__init__.py)
- [aios/tool/manager.py](aios/tool/manager.py)
- [aios/tool/mcp_server.py](aios/tool/mcp_server.py)
- [aios/tool/virtual_env/__init__.py](aios/tool/virtual_env/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/__init__.py](aios/tool/virtual_env/accessibility_tree_wrap/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py)
- [aios/tool/virtual_env/controllers/__init__.py](aios/tool/virtual_env/controllers/__init__.py)

</details>



This page covers the tool management subsystem in AIOS: the `ToolManager` class, the MCP server integration, tool invocation via `ToolSyscall`, and the utilities for tool calling. For information on the scheduler dispatching tool requests, see [Scheduler](#2.3). For the syscall queuing mechanism, see [Request Queues](#2.4).

---

## Overview

The tool subsystem allows agents to invoke external functions and desktop environments. The central class is `ToolManager` ([aios/tool/manager.py:16-119]()), which manages the lifecycle of the Model Context Protocol (MCP) server and dispatches syscalls to specific tool implementations.

**Tool request flow diagram:**

```mermaid
flowchart TD
    A["Agent (Cerebrum SDK)"] -->|"POST /query\n query_type=tool"| B["runtime/launch.py\n handle_query()"]
    B --> C["SyscallExecutor\n execute_tool_syscall()"]
    C -->|"ToolSyscall"| D["global_tool_req_queue\n (ToolRequestQueue)"]
    D -->|"get_tool_syscall()"| E["FIFOScheduler /\n RRScheduler\n process_tool_requests()"]
    E -->|"address_request(syscall)"| F["ToolManager\n address_request()"]
    F -->|"from_preloaded()"| G["AutoTool\n (cerebrum.interface)"]
    G -->|"tool.run(params)"| H["Tool Result"]
    H -->|"ToolResponse"| F
    F --> E
    E --> C
    C --> B
    B --> A
```

Sources: [aios/tool/manager.py:80-119](), [aios/syscall/syscall.py:196-216](), [runtime/launch.py:698-703](), [aios/scheduler/fifo_scheduler.py:288-314]()

---

## Configuration & MCP Integration

The `ToolManager` manages an MCP server as a background subprocess. This server, typically defined in `aios/tool/mcp_server.py`, provides a standardized interface for tools like mouse control, typing, and screenshot capture ([aios/tool/mcp_server.py:25-136]()).

### MCP Server Lifecycle
- **Startup**: `_start_mcp_server()` ([aios/tool/manager.py:27-52]()) uses `subprocess.Popen` to launch the script defined by `mcp_server_script_path` in `config.yaml`.
- **Shutdown**: `_stop_mcp_server()` ([aios/tool/manager.py:53-73]()) gracefully terminates the process, falling back to a `kill()` signal if it fails to exit within 5 seconds.
- **Path Resolution**: The path is retrieved via `config.get_mcp_server_script_path()` ([aios/config/config_manager.py:213-217]()).

| Endpoint | Method | Description |
|---|---|---|
| `/get/mcp/server` | GET | Returns the configured path of the MCP server script ([runtime/launch.py:390-400]()) |

Sources: [aios/tool/manager.py:27-73](), [aios/tool/mcp_server.py:6-136](), [aios/config/config_manager.py:213-217]()

---

## ToolManager Implementation

The `ToolManager` ensures thread-safe tool execution and prevents resource contention through a conflict mapping system.

### Tool Conflict Management
To prevent race conditions where multiple agents might attempt to use the same tool simultaneously, `ToolManager` maintains a `tool_conflict_map` protected by a `threading.Lock` ([aios/tool/manager.py:22-23]()). 

### Dispatching Requests
The `address_request(syscall)` method ([aios/tool/manager.py:80-115]()):
1. Iterates through `tool_calls` in the syscall query.
2. Checks the `tool_conflict_map` to see if the tool is currently busy.
3. If available, it loads the tool via `load_tool_instance()` which uses `AutoTool.from_preloaded()` ([aios/tool/manager.py:117-119]()).
4. Executes `tool.run(params=tool_params)` and returns a `ToolResponse`.

**ToolManager component diagram:**

```mermaid
flowchart LR
    subgraph "ToolManager (aios/tool/manager.py)"
        TM["ToolManager\n__init__()"]
        SCM["_start_mcp_server()"]
        STM["_stop_mcp_server()"]
        CLN["cleanup()"]
        AR["address_request(syscall)"]
        LTI["load_tool_instance(tool_org_and_name)"]
        TCM["tool_conflict_map\n+ tool_conflict_map_lock"]
    end

    TM -->|"on init"| SCM
    SCM -->|"subprocess.Popen"| MCP["mcp_server.py\n(background process)"]
    CLN --> STM
    STM -->|"terminate/kill"| MCP

    AR --> TCM
    AR --> LTI
    LTI -->|"AutoTool.from_preloaded()"| AT["cerebrum.interface.AutoTool"]
    AT -->|"tool.run(params)"| TR["ToolResponse"]
```

Sources: [aios/tool/manager.py:16-119](), [runtime/launch.py:199-215]()

---

## Tool Calling Utilities

Since many LLMs (especially open-source ones) do not natively support tool-calling schemas, AIOS provides utility functions in `aios/llm_core/utils.py` to format prompts and parse responses.

- **Prompt Injection**: `merge_messages_with_tools()` ([aios/llm_core/utils.py:12-57]()) appends a JSON-formatted list of available tools and a "format prompt" to the agent's last message, instructing the LLM on how to generate a tool call.
- **JSON Extraction**: `parse_json_format()` ([aios/llm_core/utils.py:91-132]()) uses regular expressions to extract JSON objects or arrays from the LLM's raw text response.
- **ID Generation**: `generator_tool_call_id()` ([aios/llm_core/utils.py:161-176]()) generates unique UUIDs for tool calls to track execution.
- **Format Decoders**: Specific decoders exist for different backends, such as `decode_hf_tool_calls()` ([aios/llm_core/utils.py:134-159]()) and `decode_litellm_tool_calls()` ([aios/llm_core/utils.py:178-210]()).

Sources: [aios/llm_core/utils.py:12-210]()

---

## Computer-Use Virtual Environment (LiteCUA)

AIOS integrates with **LiteCUA**, a specialized environment for desktop automation. The MCP server (`aios/tool/mcp_server.py`) acts as a bridge to a `DesktopEnv` instance ([aios/tool/mcp_server.py:14-16]()), exposing tools for:
- **Mouse Control**: `move_mouse`, `click`, `mouse_down`, `mouse_up`.
- **Keyboard Interaction**: `typing`, `drag_and_drop`.
- **OS Operations**: `switch_applications`, `scroll`, `screenshot`.

The subsystem includes a heuristic accessibility tree retriever ([aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-102]()) that filters XML nodes based on visibility and interactive properties to help agents understand the GUI state.

For details, see [Computer-Use Virtual Environment (LiteCUA)](#3.4.1).

Sources: [aios/tool/mcp_server.py:26-136](), [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-102]()

---

# Page: Computer-Use Virtual Environment (LiteCUA)

# Computer-Use Virtual Environment (LiteCUA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/tool/__init__.py](aios/tool/__init__.py)
- [aios/tool/mcp_server.py](aios/tool/mcp_server.py)
- [aios/tool/virtual_env/__init__.py](aios/tool/virtual_env/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/__init__.py](aios/tool/virtual_env/accessibility_tree_wrap/__init__.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py)
- [aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py](aios/tool/virtual_env/accessibility_tree_wrap/relevant_retrieve.py)
- [aios/tool/virtual_env/controllers/__init__.py](aios/tool/virtual_env/controllers/__init__.py)
- [aios/tool/virtual_env/controllers/python.py](aios/tool/virtual_env/controllers/python.py)
- [aios/tool/virtual_env/controllers/setup.py](aios/tool/virtual_env/controllers/setup.py)
- [aios/tool/virtual_env/desktop_env.py](aios/tool/virtual_env/desktop_env.py)
- [aios/tool/virtual_env/providers/README.md](aios/tool/virtual_env/providers/README.md)

</details>



The Computer-Use Virtual Environment (LiteCUA) provides a standardized interface for AI agents to interact with desktop operating systems. It abstracts complex virtualization management into a Gymnasium-compatible interface, allowing agents to perform GUI automation, terminal operations, and file manipulations across various platforms and virtualization backends.

## Architecture Overview

LiteCUA is built around the `DesktopEnv` class, which serves as the primary interface for agent interaction. It coordinates between virtualization providers, system controllers, and an Model Context Protocol (MCP) bridge to expose computer-use capabilities as tools.

### Component Relationship Diagram

The following diagram illustrates how the natural language space (agent instructions) bridges to code entities via the `DesktopEnv` and `PythonController`.

"LiteCUA Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        [Agent_Instruction] --> [Tool_Call]
    end

    subgraph "AIOS Kernel Space"
        [Tool_Call] --> [MCPServerBridge]
        [MCPServerBridge] -- "mcp.tool" --> [mcp_server.py]
    end

    subgraph "LiteCUA Execution Space"
        [mcp_server.py] -- "execute_command" --> [DesktopEnv]
        [DesktopEnv] -- "Python_Code" --> [PythonController]
        [PythonController] -- "HTTP_POST /execute" --> [VM_Agent_Server]
        
        subgraph "Virtualization Providers"
            [DesktopEnv] -- "start_emulator" --> [VMwareProvider]
            [DesktopEnv] -- "start_emulator" --> [DockerProvider]
            [DesktopEnv] -- "start_emulator" --> [CloudProviders]
        end
    end

    subgraph "Guest OS (VM/Container)"
        [VM_Agent_Server] -- "pyautogui" --> [GUI_Actions]
        [VM_Agent_Server] -- "subprocess" --> [Terminal_Actions]
    end
```
**Sources:** [aios/tool/mcp_server.py:16-117](), [aios/tool/virtual_env/desktop_env.py:22-109](), [aios/tool/virtual_env/controllers/python.py:112-144]()

## DesktopEnv Gym Interface

The `DesktopEnv` class implements the `gym.Env` interface, providing a lifecycle for desktop automation tasks.

### Key Lifecycle Methods
- `__init__`: Initializes the VM manager and provider (VMware, VirtualBox, Docker, AWS, Azure, GCP) [aios/tool/virtual_env/desktop_env.py:27-96]().
- `reset()`: Reverts the VM to a specific snapshot (default `init_state`), starts the emulator, and performs task-specific setup via the `SetupController` [aios/tool/virtual_env/desktop_env.py:131-154]().
- `_get_obs()`: Captures the current state of the environment, including screenshots, accessibility trees, and terminal output [aios/tool/virtual_env/desktop_env.py:159-167]().
- `close()`: Stops the emulator and releases virtualization resources [aios/tool/virtual_env/desktop_env.py:127-129]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:22-167]()

## VM Providers and Controllers

LiteCUA supports a wide range of virtualization backends through a provider abstraction layer.

### Virtualization Providers
The environment uses `create_vm_manager_and_provider` to instantiate the appropriate backend [aios/tool/virtual_env/desktop_env.py:63-63](). Supported providers include:
- **Local:** VMware, VirtualBox, Docker.
- **Cloud:** AWS, Azure, GCP.

### System Controllers
Two primary controllers manage the internal state of the guest OS:
1.  **PythonController**: Handles runtime execution. It communicates with an HTTP server inside the VM to execute Python snippets (primarily using `pyautogui`), retrieve screenshots, and fetch the accessibility tree [aios/tool/virtual_env/controllers/python.py:13-110]().
2.  **SetupController**: Handles environment preparation. It performs actions such as downloading files, uploading local assets, changing wallpapers, and configuring browser settings before a task begins [aios/tool/virtual_env/controllers/setup.py:31-135]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:63-110](), [aios/tool/virtual_env/controllers/python.py:13-110](), [aios/tool/virtual_env/controllers/setup.py:31-135]()

## MCP Server Bridge

LiteCUA integrates with the AIOS Kernel via an MCP server (`aios/tool/mcp_server.py`). This bridge exposes desktop actions as high-level tools that agents can invoke.

| Tool Name | Description | Implementation |
| :--- | :--- | :--- |
| `move_mouse` | Moves mouse to X/Y coordinates | `pyautogui.moveTo(x, y)` |
| `click` | Clicks at current or specified position | `pyautogui.click(...)` |
| `typing` | Types text with optional overwrite/enter | `pyautogui.write(text)` |
| `switch_applications` | Switches focus using `wmctrl` | Linux window management commands |
| `drag_and_drop` | Drags from (x1, y1) to (x2, y2) | `pyautogui.dragTo(...)` |
| `scroll` | Scrolls vertically or horizontally | `pyautogui.vscroll` / `hscroll` |

**Sources:** [aios/tool/mcp_server.py:26-133]()

## Accessibility Tree Retrieval

LiteCUA provides a heuristic-based mechanism to process the OS accessibility tree, which is essential for agents to understand GUI structure without relying solely on vision.

### Processing Pipeline
1.  **Retrieval**: `PythonController.get_accessibility_tree()` fetches the XML representation from the guest OS [aios/tool/virtual_env/controllers/python.py:45-65]().
2.  **Parsing**: `find_leaf_nodes` traverses the XML to identify interactive elements [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-26]().
3.  **Filtering**: `judge_node` filters nodes based on visibility, enabled state, and platform-specific attributes (Ubuntu vs. Windows) [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:38-91]().
4.  **Annotation**: `draw_bounding_boxes` can overlay detected elements onto screenshots for debugging or visual reasoning [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:105-167]().

"Accessibility Tree Data Flow"
```mermaid
graph LR
    [Guest_OS] -- "XML_Data" --> [PythonController_get_accessibility_tree]
    [PythonController_get_accessibility_tree] -- "ET.fromstring" --> [find_leaf_nodes]
    [find_leaf_nodes] -- "Node_Iteration" --> [judge_node]
    [judge_node] -- "Filtering_Logic" --> [filter_nodes]
    [filter_nodes] -- "Annotated_Nodes" --> [draw_bounding_boxes]
```
**Sources:** [aios/tool/virtual_env/controllers/python.py:45-65](), [aios/tool/virtual_env/accessibility_tree_wrap/heuristic_retrieve.py:8-167]()

## Evaluator Framework

LiteCUA includes an evaluator framework to benchmark agent performance on desktop tasks.

### Evaluation Logic
The `DesktopEnv` utilizes evaluators and metrics defined in `virtual_env.evaluators` [aios/tool/virtual_env/desktop_env.py:13-14]().
- **Getters**: Extract specific data from the environment (e.g., file content, URL in browser) [aios/tool/virtual_env/desktop_env.py:19-19]().
- **Metrics**: Compare the actual state against the expected state to return a success score [aios/tool/virtual_env/desktop_env.py:18-18]().
- **Task Config**: The `_set_task_info` method loads task definitions, which include the initial setup requirements and the evaluation criteria [aios/tool/virtual_env/desktop_env.py:149-154]().

**Sources:** [aios/tool/virtual_env/desktop_env.py:13-154]()

---

# Page: Configuration and Deployment

# Configuration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)

</details>



This document covers the configuration management system and deployment strategies for AIOS. It explains how to configure API keys, LLM backends, and system parameters, as well as how to deploy AIOS in various modes (local, remote, and virtualized). For information about using the CLI commands interactively, see [CLI Commands](#4.4). For details on LLM backend configuration, see [LLM Backends](#3.1.1).

## Purpose and Scope

This page documents:
- The configuration system architecture (`ConfigManager`, `config.yaml`, `.env` files)
- Supported deployment modes (Local Kernel, Remote Kernel, Remote Kernel Dev, Personal Remote Kernel, Personal Remote Virtual Kernel)
- Installation procedures using `install.sh`
- Configuration refresh mechanisms
- Environment variable management

---

## Configuration Architecture

### ConfigManager Singleton

The AIOS configuration system is centralized through the `ConfigManager` class, which implements a singleton pattern to ensure consistent configuration access across all components.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigYAML["config.yaml<br/>/aios/config/config.yaml"]
        EnvFile[".env<br/>~/.aios-1/.env"]
        EnvVars["Environment Variables<br/>OPENAI_API_KEY, etc."]
    end
    
    subgraph "ConfigManager Singleton"
        CMInstance["ConfigManager<br/>config_manager.py:5-35"]
        LoadMethod["load_config()<br/>config_manager.py:50-61"]
        SaveMethod["save_config()<br/>config_manager.py:63-68"]
        RefreshMethod["refresh()<br/>config_manager.py:103-107"]
        GetAPIKey["get_api_key(provider)<br/>config_manager.py:109-150"]
        GetLLMsConfig["get_llms_config()<br/>config_manager.py:152-163"]
        GetStorageConfig["get_storage_config()<br/>config_manager.py:174-185"]
        GetMemoryConfig["get_memory_config()<br/>config_manager.py:187-198"]
        GetToolConfig["get_tool_config()<br/>config_manager.py:200-211"]
    end
    
    subgraph "Component Consumers"
        LLMAdapter["LLM Adapter"]
        MemoryMgr["Memory Manager"]
        StorageMgr["Storage Manager"]
        ToolMgr["Tool Manager"]
        Scheduler["Scheduler"]
    end
    
    ConfigYAML -->|Primary Source| LoadMethod
    EnvFile -->|Fallback| GetAPIKey
    EnvVars -->|Fallback| GetAPIKey
    
    LoadMethod --> CMInstance
    CMInstance --> GetAPIKey
    CMInstance --> GetLLMsConfig
    CMInstance --> GetStorageConfig
    CMInstance --> GetMemoryConfig
    CMInstance --> GetToolConfig
    
    RefreshMethod -->|Reloads| LoadMethod
    SaveMethod -->|Writes| ConfigYAML
    
    GetLLMsConfig --> LLMAdapter
    GetMemoryConfig --> MemoryMgr
    GetStorageConfig --> StorageMgr
    GetToolConfig --> ToolMgr
```

**Sources:** [aios/config/config_manager.py:1-211](), [aios/config/config.yaml.example:1-116]()

### Configuration File Structure

The primary configuration file is `config.yaml`, which contains hierarchical configuration for all AIOS subsystems. A template is provided in `config.yaml.example`.

| Section | Purpose | Key Fields |
|---------|---------|------------|
| `api_keys` | API credentials for LLM providers | `openai`, `gemini`, `groq`, `anthropic`, `huggingface` |
| `llms` | LLM model configurations | `models[]`, `router`, `log_mode`, `use_context_manager` |
| `llms.models[]` | Individual model configurations | `name`, `backend`, `hostname`, `max_gpu_memory`, `eval_device` |
| `llms.router` | Routing strategy settings | `strategy` (e.g., "sequential"), `bootstrap_url` |
| `memory` | Memory manager settings | `provider` ("in-house", "mem0", "zep"), `auto_extract`, `auto_inject` |
| `storage` | Storage manager settings | `root_dir`, `use_vector_db` |
| `scheduler` | Scheduler settings | `log_mode` |
| `agent_factory` | Agent factory settings | `max_workers`, `log_mode` |
| `server` | Server network settings | `host`, `port` |

**Sources:** [aios/config/config.yaml.example:1-116](), [aios/config/config_manager.py:152-211]()

### Configuration Loading Priority

The `ConfigManager` follows a specific priority order when loading configuration values, particularly for API keys.

```mermaid
graph TD
    Request["get_api_key(provider)"]
    
    CheckConfig{"config.yaml<br/>api_keys[provider]<br/>exists?"}
    
    CheckEnv{"Environment variable<br/>exists?"}
    
    ReturnConfig["Return value from<br/>config.yaml"]
    ReturnEnv["Return value from<br/>environment variable"]
    ReturnNone["Return None"]
    
    Request --> CheckConfig
    CheckConfig -->|Yes| ReturnConfig
    CheckConfig -->|No| CheckEnv
    CheckEnv -->|Yes| ReturnEnv
    CheckEnv -->|No| ReturnNone
```

The environment variable mapping for API keys as defined in `ConfigManager`:

| Provider | Config Key | Environment Variable |
|----------|-----------|---------------------|
| OpenAI | `api_keys.openai` | `OPENAI_API_KEY` |
| Gemini | `api_keys.gemini` | `GEMINI_API_KEY` |
| Groq | `api_keys.groq` | `GROQ_API_KEY` |
| Anthropic | `api_keys.anthropic` | `ANTHROPIC_API_KEY` |
| HuggingFace | `api_keys.huggingface.auth_token` | `HF_AUTH_TOKEN` |

**Sources:** [aios/config/config_manager.py:109-150](), [aios/config/config.yaml.example:4-11]()

---

## Deployment Modes

AIOS supports multiple deployment architectures to accommodate different use cases, from single-machine development to distributed production environments.

### Mode 1: Local Kernel Mode (Ollama/Local HF)

In this mode, AIOS runs on a single machine, often utilizing local inference engines like Ollama.

```mermaid
graph TB
    subgraph "Single Machine"
        subgraph "AIOS Kernel"
            Launch["runtime.launch"]
            Adapter["LLMAdapter"]
        end
        
        subgraph "Local Backends"
            Ollama["OllamaBackend<br/>local.py:237"]
            HFLocal["HfLocalBackend<br/>local.py:8"]
        end
    end
    
    Launch --> Adapter
    Adapter --> Ollama
    Adapter --> HFLocal
```

**Sources:** [aios/llm_core/local.py:8-237](), [aios/config/config.yaml.example:34-48]()

### Mode 2: Inference Server Mode (vLLM)

This mode utilizes a dedicated high-performance inference server like vLLM, which AIOS communicates with via HTTP.

```mermaid
graph LR
    subgraph "AIOS Machine"
        VLLMBackend["VLLMLocalBackend<br/>local.py:123"]
    end
    
    subgraph "Inference Server"
        VLLMServer["vLLM Serve<br/>Port 8091"]
    end
    
    VLLMBackend -->|"HTTP/JSON"| VLLMServer
```

**Sources:** [aios/llm_core/local.py:123-165](), [aios/config/config.yaml.example:49-56]()

---

## Installation System

### Installation Script

The `install.sh` script automates the creation of the AIOS environment.

1. **Virtual Environment**: Creates a dedicated `venv` in the installation directory.
2. **Dependency Management**: Installs required packages.
3. **Environment Setup**: Configures the `ENV_FILE` (typically `.env`) and `PID_FILE`.

**Sources:** [install/install.sh:1-470]()

---

## CLI Command System

The `aios` CLI provides a unified interface for managing the kernel lifecycle and configuration.

| Command | Implementation Site | Description |
|---------|---------------------|-------------|
| `start` | `install.sh:100-119` | Launches the kernel via `runtime.launch`. |
| `stop` | `install.sh:121-130` | Terminates the process found in `PID_FILE`. |
| `restart` | `install.sh:132-136` | Executes stop followed by start. |
| `update` | `install.sh:138-193` | Pulls latest code and updates dependencies. |
| `env add` | `install.sh:213-244` | Adds API keys to the `.env` file. |
| `refresh` | `install.sh:293-304` | Triggers the `/core/refresh` endpoint to reload `config.yaml`. |

**Sources:** [install/install.sh:100-366]()

---

## LLM Backend Configuration

### Backend Initialization Flow

When the kernel starts, the `LLMAdapter` initializes backends based on `config.yaml`.

```mermaid
graph TD
    GetConfig["config.get_llms_config()"]
    
    subgraph "Initialization"
        InitOllama["OllamaBackend<br/>local.py:237"]
        InitVLLM["VLLMLocalBackend<br/>local.py:123"]
        InitHF["HfLocalBackend<br/>local.py:8"]
    end
    
    GetConfig --> InitOllama
    GetConfig --> InitVLLM
    GetConfig --> InitHF
```

### Dynamic Registration (Ollama)

AIOS supports dynamic registration of Ollama models that are available on the local server but not explicitly listed in `config.yaml`. This is handled by `_dynamic_register_ollama_model` which queries the Ollama `/api/tags` endpoint.

**Sources:** [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:8-13](), [aios/llm_core/local.py:237-302]()

### HuggingFace Local Backend

The `HfLocalBackend` can load models locally using `transformers` or connect to a remote HuggingFace inference endpoint if a `hostname` is provided.

**Sources:** [aios/llm_core/local.py:8-48]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [aios/config/config_manager.py](aios/config/config_manager.py)
- [aios/llm_core/local.py](aios/llm_core/local.py)
- [runtime/launch_kernel.sh](runtime/launch_kernel.sh)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)

</details>



The AIOS Configuration System provides a centralized mechanism for managing settings and preferences across the entire AI Agent Operating System kernel. This page documents the configuration architecture, file structure, the `ConfigManager` singleton, and how environment variables integrate with the system.

## 1. Configuration System Overview

The configuration system allows AIOS components to share consistent settings and enables users to customize their installation without modifying code. It consists of a YAML configuration file, a singleton manager class, and environment variable integration for sensitive credentials.

**Diagram: Configuration Space to Code Entity Space**

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        ConfigYAML["config.yaml File"]
        EnvVars["Environment Variables"]
    end

    subgraph "Code Entity Space (aios/config/config_manager.py)"
        ConfigMgr["ConfigManager Singleton"]
        GetMethods["Getter Methods (e.g., get_llms_config)"]
        UpdateMethods["Update Methods (e.g., update_api_key)"]
    end

    subgraph "Kernel Components (runtime/launch.py)"
        LLMAdapter["LLMAdapter"]
        MemMgr["MemoryManager"]
        StorageMgr["StorageManager"]
        ToolMgr["ToolManager"]
        Scheduler["Scheduler"]
    end

    ConfigYAML -->|"yaml.safe_load"| ConfigMgr
    EnvVars -->|"os.environ.get"| ConfigMgr
    ConfigMgr --> GetMethods
    GetMethods -->|"initialize_components()"| LLMAdapter
    GetMethods -->|"initialize_components()"| MemMgr
    GetMethods -->|"initialize_components()"| StorageMgr
    GetMethods -->|"initialize_components()"| ToolMgr
    GetMethods -->|"initialize_components()"| Scheduler
```

Sources: [aios/config/config_manager.py:5-264](), [aios/config/config.yaml.example:1-116](), [runtime/launch.py:277-325]()

## 2. Configuration File Structure

The primary configuration file is `config.yaml`, located in the `aios/config/` directory. This file contains settings organized into sections for various system components.

### 2.1 Configuration Sections

| Section | Key Fields | Description |
|---------|-----------|-------------|
| `api_keys` | `openai`, `gemini`, `groq`, `anthropic`, `huggingface` | API keys for external providers [aios/config/config.yaml.example:4-12]() |
| `llms` | `models`, `router`, `log_mode`, `use_context_manager` | Model list and routing strategy [aios/config/config.yaml.example:14-63]() |
| `memory` | `provider`, `auto_extract`, `auto_inject`, `mem0`, `zep` | Memory provider and personalization [aios/config/config.yaml.example:64-101]() |
| `storage` | `root_dir`, `use_vector_db` | LSFS root and vector indexing [aios/config/config.yaml.example:102-105]() |
| `scheduler` | `log_mode` | Task scheduler logging [aios/config/config.yaml.example:106-108]() |
| `agent_factory` | `max_workers`, `log_mode` | Thread pool for agent execution [aios/config/config.yaml.example:109-112]() |
| `server` | `host`, `port` | FastAPI server bind address [aios/config/config.yaml.example:113-116]() |

Sources: [aios/config/config.yaml.example:1-116]()

### 2.2 LLM and Memory Configuration Details

The `llms.models` array allows defining multiple backends. Each entry requires a `name` and `backend` (e.g., `openai`, `ollama`, `huggingface`, `vllm`). For local/self-hosted backends like `ollama` or `vllm`, a `hostname` is required [aios/config/config.yaml.example:34-56]().

The `memory` section supports multiple providers (`in-house`, `mem0`, `zep`). When using `mem0`, sub-configurations for `llm`, `embedder`, and `vector_store` are required [aios/config/config.yaml.example:78-96]().

Sources: [aios/config/config.yaml.example:34-96](), [aios/llm_core/local.py:14-48]()

## 3. ConfigManager Singleton

The `ConfigManager` class [aios/config/config_manager.py:5-264]() is the central component that interacts with the configuration file.

### 3.1 Singleton Implementation

`ConfigManager` uses `__new__` to ensure only one instance exists [aios/config/config_manager.py:26-35](). The instance is initialized with the path to `config.yaml` relative to its own file location [aios/config/config_manager.py:42-49]().

### 3.2 API Key Precedence

The `get_api_key(provider)` method [aios/config/config_manager.py:109-150]() implements a fallback mechanism:
1. **File Precedence**: It first checks the `api_keys` section in `config.yaml` [aios/config/config_manager.py:128-132]().
2. **Environment Fallback**: If not found in the file, it checks OS environment variables using a predefined map (e.g., `OPENAI_API_KEY`, `HF_AUTH_TOKEN`) [aios/config/config_manager.py:137-148]().

**Diagram: API Key Resolution Logic**

```mermaid
flowchart TD
    Start["ConfigManager.get_api_key(provider)"] --> CheckFile{"Exists in\nconfig.yaml?"}
    CheckFile -->|"Yes"| ReturnFile["Return from YAML"]
    CheckFile -->|"No"| MapEnv["Map provider to\nEnv Var Name"]
    MapEnv --> CheckEnv{"os.environ.get()"}
    CheckEnv -->|"Found"| ReturnEnv["Return from Environment"]
    CheckEnv -->|"Not Found"| ReturnNone["Return None"]
```

Sources: [aios/config/config_manager.py:109-150]()

## 4. Configuration Lifecycle

### 4.1 Loading and Initialization

At module import time, a global `config` instance is created [aios/config/config_manager.py:263-264](). The kernel `initialize_components()` function [runtime/launch.py:277-325]() calls various getters like `get_llms_config()` to pass parameters to resource manager constructors.

### 4.2 Save and Refresh Cycle

The system supports runtime updates via the following mechanisms:
- **Save**: `save_config()` writes the current `self.config` dict back to `config.yaml` using `yaml.safe_dump` [aios/config/config_manager.py:63-68]().
- **Refresh**: `refresh()` reloads the file from disk [aios/config/config_manager.py:103-107]().
- **Kernel Update**: The FastAPI endpoint `/core/config/update` [runtime/launch.py:713-757]() allows updating API keys at runtime. It updates the config, saves it, and then calls `refresh_configuration()` to re-initialize kernel components [runtime/launch.py:750-756]().

**Diagram: Runtime Configuration Update Flow**

```mermaid
sequenceDiagram
    participant Client as "API Client"
    participant Launch as "runtime/launch.py"
    participant CM as "ConfigManager"
    participant File as "config.yaml"

    Client->>Launch: "POST /core/config/update"
    Launch->>CM: "update_api_key(provider, key)"
    CM->>CM: "Update self.config"
    CM->>File: "save_config() (safe_dump)"
    Launch->>Launch: "refresh_configuration()"
    Launch->>CM: "refresh() (safe_load)"
    Launch->>Launch: "initialize_components()"
    Note over Launch: All managers (LLM, Memory, etc.) re-instantiated
```

Sources: [aios/config/config_manager.py:63-107](), [runtime/launch.py:713-757](), [runtime/launch.py:277-325]()

## 5. Component Specific Configuration

### 5.1 LLM Backend Resolution

The `LLMAdapter` uses the configuration to decide whether to load a model locally or connect to a remote server. For example, `HfLocalBackend` checks if a `hostname` is provided in the config; if so, it uses `inference_online` via LiteLLM instead of loading the model into local GPU memory [aios/llm_core/local.py:35-42]().

### 5.2 Tool MCP Configuration

The `ToolManager` retrieves the MCP server script path via `config.get_mcp_server_script_path()` [aios/config/config_manager.py:213-217](). This method automatically joins the current working directory with the path specified in `config.yaml` under the `tool` section.

Sources: [aios/llm_core/local.py:35-42](), [aios/config/config_manager.py:213-217](), [aios/config/config.yaml.example:102-105]()

---

# Page: Deployment Modes

# Deployment Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.env.example](.env.example)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [requirements.txt](requirements.txt)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)

</details>



AIOS supports multiple deployment configurations to accommodate different use cases, from local development to distributed agent execution across multiple machines. This page documents both the kernel deployment modes (how the AIOS kernel and SDK are distributed across machines) and the LLM backend configurations (how the kernel connects to language models).

For information about the general configuration system, see page 4.1.

## Key Terminology

Before exploring the deployment modes, it's important to understand the key terminology used:

- **AHM (Agent Hub Machine)**: Central server that hosts the agent marketplace/repository where users can publish, download, and share agents.
- **AUM (Agent UI Machine)**: Client machine that provides user interface for interacting with agents (web UI, terminal UI).
- **ADM (Agent Development Machine)**: Development environment where agent developers write, debug and test their agents.
- **ARM (Agent Running Machine)**: Execution environment where agents actually run and perform tasks.

**Machine Role Definitions**

```mermaid
flowchart TD
    AHM["AHM\n(Agent Hub Machine)"]
    AUM["AUM\n(Agent UI Machine)"]
    ADM["ADM\n(Agent Development Machine)"]
    ARM["ARM\n(Agent Running Machine)"]

    AHM -->|"Provides agents to"| ARM
    ADM -->|"Publishes agents to"| AHM
    AUM -->|"Controls agents on"| ARM
```

Sources: [README.md:62-67]()

## Deployment Architecture Overview

Each deployment mode represents a different arrangement of the AIOS kernel and SDK across machines, determining how components communicate with each other.

**AIOS Component Communication by Mode**

The diagram below maps the key code components (`runtime/launch.py`, `cerebrum.utils.communication.aios_kernel_url`) to the two supported communication paths.

```mermaid
flowchart TD
    subgraph "Agent Process"
        Agent["Agent Application"]
        SDK["Cerebrum SDK\n(cerebrum.llm.apis,\ncereberum.memory.apis, etc.)"]
        Agent -->|"calls"| SDK
    end

    subgraph "AIOS Kernel Process\n(runtime/launch.py)"
        FastAPI["FastAPI app\nPOST /query"]
        LLMMgr["LLMManager"]
        MemMgr["MemoryManager"]
        StorageMgr["StorageManager"]
        ToolMgr["ToolManager"]
        FastAPI --> LLMMgr
        FastAPI --> MemMgr
        FastAPI --> StorageMgr
        FastAPI --> ToolMgr
    end

    SDK -->|"Local Mode:\nHTTP localhost:8000"| FastAPI
    SDK -->|"Remote Mode:\naios_kernel_url = http://SERVER:8000"| FastAPI
```

Sources: [README.md:20-24](), [README.md:12-19](), [tests/modules/llm/ollama/test_single.py:2-3]()

## Currently Supported Deployment Modes

AIOS currently supports two deployment modes officially, with additional modes planned for future releases.

### Mode 1: Local Kernel Mode

The AIOS kernel and agents run on the same machine. This is the default setup for development, testing, and single-user scenarios.

**Local Kernel Mode — Code-Level View**

```mermaid
flowchart TD
    subgraph "Single Machine"
        launch_kernel_sh["runtime/launch_kernel.sh\n→ python -m runtime.launch"]
        launch_kernel_sh -->|"starts"| uvicorn["uvicorn\nruntime.launch:app\n--host 0.0.0.0 --port 8000"]
        uvicorn -->|"serves"| FastAPI["FastAPI app\n(runtime/launch.py)"]
        FastAPI --> LLMMgr["LLMManager"]
        FastAPI --> MemMgr["MemoryManager"]
        FastAPI --> StorageMgr["StorageManager"]
        FastAPI --> ToolMgr["ToolManager"]

        AgentProc["Agent Process\n(Cerebrum SDK)"]
        AgentProc -->|"POST localhost:8000/query"| FastAPI
    end

    subgraph "AHM (External)"
        AgentHub["Agent Hub / AIOS Foundation"]
    end

    AgentProc -.-|"download agents"| AgentHub
```

**Features:**
- Agent users can download agents from the Agent Hub and run them locally
- Agent developers can develop, test, and upload agents from the same machine
- Simplest complete AIOS environment

The `runtime/launch_kernel.sh` script executes `python -m runtime.launch`, which starts the FastAPI application via uvicorn. The `ConfigManager` singleton loads `aios/config/config.yaml` on startup to initialize all resource managers.

Sources: [README.md:70-79](), [aios/config/config.yaml.example:1-116]()

### Mode 2: Remote Kernel Mode

The AIOS kernel runs on a server (Machine A) and agents run on a separate client machine (Machine B). Useful for resource-constrained clients such as mobile or edge devices.

**Remote Kernel Mode — Code-Level View**

```mermaid
flowchart TD
    subgraph "Machine A (ARM - Server)"
        uvicorn["uvicorn runtime.launch:app\n--host 0.0.0.0 --port 8000"]
        uvicorn -->|"serves"| FastAPI["FastAPI app\n(runtime/launch.py)"]
        FastAPI --> ResourceMgrs["LLMManager\nMemoryManager\nStorageManager\nToolManager"]
        config_yaml["aios/config/config.yaml\nserver.host: 0.0.0.0"] -->|"read by ConfigManager"| FastAPI
    end

    subgraph "Machine B (AUM/ADM - Client)"
        AgentProc["Agent Process"]
        CerebrumSDK["Cerebrum SDK\n(cerebrum.utils.communication\naios_kernel_url)"]
        AgentProc --> CerebrumSDK
    end

    CerebrumSDK -->|"HTTP POST http://MachineA:8000/query"| FastAPI
```

**Features:**
- Agents on Machine B interact with the kernel on Machine A over HTTP
- Machine B only needs the Cerebrum SDK installed (not the AIOS kernel)
- Machine A requires both AIOS kernel and Cerebrum SDK installed

**Installation requirements:**
- **Machine A (server):** AIOS kernel + Cerebrum SDK
- **Machine B (client):** Cerebrum SDK only

In this mode, the kernel is started with `--host 0.0.0.0` so it accepts connections from any network interface. The client SDK's `aios_kernel_url` must point to Machine A's IP address.

Sources: [README.md:80-89](), [requirements.txt:14](), [aios/config/config.yaml.example:113-116]()

## Configuring Deployment Modes

### Local Kernel Mode Configuration

1. Install both AIOS kernel and SDK on the same machine (Cerebrum is included as a dependency in `requirements.txt`):

```bash
git clone https://github.com/agiresearch/AIOS.git
cd AIOS
pip install -r requirements.txt
```

2. Set `server.host` in `aios/config/config.yaml`:

```yaml
server:
  host: "localhost"
  port: 8000
```

3. Launch:

```bash
bash runtime/launch_kernel.sh
```

Sources: [requirements.txt:14](), [aios/config/config.yaml.example:113-116]()

### Remote Kernel Mode Configuration

**Machine A (server):**

1. Install AIOS kernel and Cerebrum SDK.
2. Set `aios/config/config.yaml`:

```yaml
server:
  host: "0.0.0.0"
  port: 8000
```

3. Launch the kernel:

```bash
python3 -m uvicorn runtime.launch:app --host 0.0.0.0 --port 8000
```

**Machine B (client):**

1. Install only the Cerebrum SDK:

```bash
pip install git+https://github.com/agiresearch/Cerebrum.git
```

2. Set the kernel URL in agent code:

```python
from cerebrum.utils.communication import aios_kernel_url
aios_kernel_url = "http://<Machine-A-IP>:8000"
```

Sources: [aios/config/config.yaml.example:113-116](), [requirements.txt:14]()

---

## LLM Backend Configurations

All LLM backends are configured under the `llms.models` list in `aios/config/config.yaml`.

**LLM Backend Mapping**

```mermaid
flowchart TD
    config_yaml["aios/config/config.yaml\nllms.models[]"]
    config_yaml -->|"backend: ollama"| OllamaBackend["OllamaBackend"]
    config_yaml -->|"backend: vllm"| VLLMLocalBackend["VLLMLocalBackend"]
    config_yaml -->|"backend: huggingface"| HfLocalBackend["HfLocalBackend"]
    config_yaml -->|"backend: openai/anthropic/etc"| LiteLLMCore["litellm.completion()"]

    OllamaBackend -->|"hostname"| OllamaServer["Ollama Server"]
    VLLMLocalBackend -->|"hostname"| vLLMServer["vLLM Server"]
    LiteLLMCore -->|"api_keys"| CloudAPIs["Cloud Provider APIs"]
```

Sources: [aios/config/config.yaml.example:13-56](), [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:24-27]()

### Local-Only with Ollama

Ollama runs a local model server. AIOS can dynamically register models available on the Ollama server even if they are not explicitly listed in the config.

**`aios/config/config.yaml` example:**

```yaml
llms:
  models:
    - name: "qwen3:1.7b"
      backend: "ollama"
      hostname: "http://localhost:11434"
```

The `LLMAdapter` handles dynamic registration via `_dynamic_register_ollama_model` which queries the Ollama `/api/tags` endpoint.

Sources: [aios/config/config.yaml.example:34-42](), [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:8-11]()

### vLLM-Based Inference Server

vLLM provides an OpenAI-compatible server for local model inference.

**`aios/config/config.yaml` example:**

```yaml
llms:
  models:
    - name: "meta-llama/Llama-3.1-8B-Instruct"
      backend: "vllm"
      hostname: "http://localhost:8091"
```

Sources: [aios/config/config.yaml.example:49-56]()

### Cloud API Providers

Cloud providers require API keys configured in `aios/config/config.yaml` or as environment variables.

**`aios/config/config.yaml` example:**

```yaml
api_keys:
  openai: "sk-..."
  anthropic: "sk-ant-..."
  groq: "gsk_..."
  gemini: "AI..."

llms:
  models:
    - name: "gpt-4o-mini"
      backend: "openai"
```

**API key environment variable fallbacks:**

| Provider in config | Environment variable |
|---|---|
| `openai` | `OPENAI_API_KEY` |
| `gemini` | `GEMINI_API_KEY` |
| `anthropic` | `ANTHROPIC_API_KEY` |
| `groq` | `GROQ_API_KEY` |

Sources: [aios/config/config.yaml.example:3-8](), [.env.example:1-4]()

### Mixed Deployments

Multiple backends can be listed simultaneously. The router selects the model based on the configured strategy (e.g., `sequential`).

**`aios/config/config.yaml` example — mixed deployment:**

```yaml
llms:
  router:
    strategy: "sequential"
  models:
    - name: "gpt-4o-mini"
      backend: "openai"
    - name: "qwen3:1.7b"
      backend: "ollama"
      hostname: "http://localhost:11434"
```

Sources: [aios/config/config.yaml.example:57-61]()

## Planned Future Deployment Modes

AIOS has three additional deployment modes planned for future releases.

### Mode 2.5: Remote Kernel Dev Mode
Developers write agent code on Machine B and deploy/test on Machine A.

### Mode 3: Personal Remote Kernel Mode
Synchronized personal AIOS instance with long-term persistent data across devices.

### Mode 4: Personal Remote Virtual Kernel Mode
Multiple users' AIOS kernel instances co-exist on the same physical machine through virtualization.

Sources: [README.md:90-127]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aios/utils/__init__.py](aios/utils/__init__.py)
- [aios/utils/commands/launch.py](aios/utils/commands/launch.py)
- [install/install.sh](install/install.sh)

</details>



This page covers the complete installation procedure for the AIOS kernel: running the installer, the resulting directory layout, API key configuration, starting the server, and verifying operation. It focuses on the infrastructure side of getting the kernel running.

For how the kernel itself initializes once it is started, see [Kernel Architecture](#2.1). For configuration of LLMs, routing, and other runtime parameters in `config.yaml`, see [Configuration System](#4.1). For available CLI commands after installation, see [CLI Commands](#4.4).

---

## Prerequisites

| Requirement | Details |
|---|---|
| **Python version** | 3.10 or 3.11 only. The installer exits if any other version is detected. |
| **git** | Required to clone the repository during installation. |
| **curl** | Used by the `aios refresh` shell command. |
| **Internet access** | Required for the initial clone and for cloud LLM provider API calls. |

Python version enforcement occurs in two places:
- During installation in [install/install.sh:43-50]()
- At every `aios start` invocation in [install/install.sh:108-113]()

---

## Running the Installer

The installer is a single Bash script located at [install/install.sh]().

```bash
bash install/install.sh
```

**What the script does, in order:**

**Installation directory layout diagram**

```mermaid
flowchart TD
    A["install/install.sh"] --> B["mkdir ~/.aios-1"]
    A --> C["mkdir ~/.local/bin"]
    B --> D["git clone REPO_URL ~/.aios-1/src"]
    D --> E["python3 -m venv ~/.aios-1/venv"]
    E --> F["pip install -r requirements.txt"]
    F --> G["prune non-kernel files from ~/.aios-1/src"]
    G --> H["touch ~/.aios-1/.env"]
    H --> I["write ~/.local/bin/aios executable"]
    I --> J["chmod +x ~/.local/bin/aios"]
```

Sources: [install/install.sh:1-70]()

---

## Resulting Directory Layout

After installation, the following paths are created:

| Path | Description |
|---|---|
| `~/.aios-1/` | Root installation directory (`INSTALL_DIR`) [install/install.sh:4]() |
| `~/.aios-1/src/` | Cloned AIOS repository (kernel source only) [install/install.sh:24]() |
| `~/.aios-1/venv/` | Dedicated Python virtual environment [install/install.sh:53]() |
| `~/.aios-1/.env` | Environment variable file (`ENV_FILE`) [install/install.sh:91]() |
| `~/.aios-1/server.pid` | PID file written on `aios start` (`PID_FILE`) [install/install.sh:90]() |
| `~/.aios-1/server.log` | Kernel stdout/stderr written by `nohup` [install/install.sh:116]() |
| `~/.local/bin/aios` | The `aios` CLI executable [install/install.sh:86]() |

The installer intentionally removes several directories and files from the cloned source to keep the installation minimal:
- `~/.aios-1/src/tests/` [install/install.sh:69]()
- `~/.aios-1/src/docs/` [install/install.sh:70]()
- `~/.aios-1/src/scripts/` (except `list_agents.py`) [install/install.sh:62-67]()
- `requirements-cuda.txt`, `.dockerignore`, `.env.example`, `.precommit-config.yaml`, `README.md`, `Dockerfile` [install/install.sh:72-80]()

Sources: [install/install.sh:62-83]()

---

## API Key Configuration

AIOS reads API keys from `~/.aios-1/.env`. The file uses simple `KEY=value` line format. Supported keys include `OPENAI_API_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, and `HF_AUTH_TOKEN` [aios/utils/commands/launch.py:8-13]().

### Setting Keys via the `aios` CLI

The generated `aios` executable provides interactive and direct methods to manage the `.env` file:

**Shell-side** (inside the generated `~/.local/bin/aios` script):

| Command | Behavior |
|---|---|
| `aios env add` | Interactive prompt for name and value; value input is hidden [install/install.sh:213-244]() |
| `aios env list` | Prints variable names only; values are masked as `****` [install/install.sh:246-259]() |

**Python-side** (handled by `handle_env_command` in [aios/utils/commands/launch.py:15-54]()):

| Command | Behavior |
|---|---|
| `aios env list` | Reads `~/.aios-1/.env`, prints names with `****` values [aios/utils/commands/launch.py:18-27]() |
| `aios env set KEY VALUE` | Parses existing file, upserts the key, rewrites the file [aios/utils/commands/launch.py:29-48]() |

The Python-side CLI reads `env_file` as `os.path.expanduser("~/.aios-1/.env")` [aios/utils/commands/launch.py:16]().

**Diagram: ENV_FILE write path**

```mermaid
flowchart LR
    user["user: aios env set KEY VALUE"] --> handler["handle_env_command(args)"]
    handler --> read["read ~/.aios-1/.env into env_vars dict"]
    read --> upsert["env_vars[args.key] = args.value"]
    upsert --> write["write all env_vars back to ENV_FILE"]
    write --> file["~/.aios-1/.env"]
    file --> loadenv["load_env() sources file on aios start"]
    loadenv --> kernel["uvicorn runtime.kernel:app"]
```

Sources: [aios/utils/commands/launch.py:15-54](), [install/install.sh:94-98](), [install/install.sh:100-119]()

---

## Starting the Kernel

```bash
aios start
```

Internally, the `start()` function in the generated `~/.local/bin/aios` performs:
1. Checks for `$PID_FILE`; exits early if the server is already running [install/install.sh:101-104]().
2. Activates `~/.aios-1/venv` [install/install.sh:105]().
3. Validates the Python version [install/install.sh:108-112]().
4. Calls `load_env()` to source `~/.aios-1/.env` into the shell environment [install/install.sh:114]().
5. Changes directory to `~/.aios-1/src` [install/install.sh:115]().
6. Launches `uvicorn runtime.kernel:app --reload` via `nohup`, redirecting output to `server.log` [install/install.sh:116]().
7. Writes the process PID to `server.pid` [install/install.sh:117]().

Sources: [install/install.sh:100-119]()

---

## Verifying the Installation

After `aios start`, allow up to 60 seconds for full initialization. Then verify:

```bash
curl http://localhost:8000/core/status
```

A successful response confirms that the kernel is accepting requests. You can also check the log file directly:

```bash
tail -f ~/.aios-1/server.log
```

---

## Configuration Refresh

If you modify API keys or `config.yaml` after the server is running, use:

```bash
aios refresh
```

The Python-side `handle_refresh_command` in [aios/utils/commands/launch.py:56-105]() refreshes the local `ConfigManager` singleton [aios/utils/commands/launch.py:62]() and sends a `POST /core/refresh` request to the running kernel [aios/utils/commands/launch.py:89-92]().

Sources: [aios/utils/commands/launch.py:56-105]()

---

## Uninstalling

```bash
aios clean
```

The `clean()` function in the generated `aios` script:
1. Stops the server if running (reads and kills `$PID_FILE`) [install/install.sh:197]().
2. Deactivates the virtual environment if active [install/install.sh:200-202]().
3. Removes `~/.aios-1/` entirely [install/install.sh:205]().
4. Removes `~/.local/bin/aios` [install/install.sh:208]().

Sources: [install/install.sh:195-211]()

---

## Installation Flow Summary

```mermaid
sequenceDiagram
    participant user as "User"
    participant installer as "install/install.sh"
    participant fs as "~/.aios-1/"
    participant bin as "~/.local/bin/aios"
    participant kernel as "runtime.kernel (uvicorn)"

    user->>installer: bash install/install.sh
    installer->>fs: mkdir INSTALL_DIR, clone repo, create venv
    installer->>fs: pip install -r requirements.txt
    installer->>fs: touch .env
    installer->>bin: write aios script + chmod +x

    user->>bin: aios env set KEY VALUE
    bin->>fs: write ~/.aios-1/.env (via handle_env_command)

    user->>bin: aios start
    bin->>fs: load_env() sources .env
    bin->>kernel: nohup uvicorn runtime.kernel:app --reload
    kernel->>fs: write server.pid

    user->>kernel: curl /core/status
    kernel-->>user: 200 OK
```

Sources: [install/install.sh:1-259](), [aios/utils/commands/launch.py:1-128]()

---

# Page: CLI Commands

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [aios/utils/__init__.py](aios/utils/__init__.py)
- [aios/utils/commands/launch.py](aios/utils/commands/launch.py)
- [install/install.sh](install/install.sh)
- [scripts/README.md](scripts/README.md)
- [scripts/list_agents.py](scripts/list_agents.py)

</details>



This page documents the `aios` command-line interface: every command, its subcommands, the flags they accept, and the internal implementation that backs them. This covers both the shell-level lifecycle commands (`start`, `stop`, etc.) and environment/agent management subcommands.

For information about the kernel API endpoints that some of these commands call, see [API Endpoints](#2.5). For the configuration system that `refresh` interacts with, see [Configuration System](#4.1). For installation and the directory layout referenced throughout this page, see [Installation and Setup](#4.3).

---

## Implementation Architecture

The `aios` CLI has two distinct implementation layers:

**Diagram: CLI Implementation Layers**

```mermaid
flowchart TD
    user["User terminal"]
    bash["~/.local/bin/aios\n(bash script, written by install.sh)"]
    python["aios/utils/commands/launch.py\n(Python entry point)"]
    argparse["aios/utils/__init__.py\nparse_global_args()"]
    pidfile["~/.aios-1/server.pid"]
    envfile["~/.aios-1/.env"]
    uvicorn["uvicorn runtime.kernel:app"]
    kernel["/core/refresh endpoint"]
    listscript["scripts/list_agents.py"]

    user -->|"aios <cmd>"| bash
    bash -->|"start/stop/restart/update/clean/refresh/env/agents"| bash
    bash -->|"env add/list/remove"| envfile
    bash -->|"start"| pidfile
    bash -->|"start"| uvicorn
    bash -->|"refresh"| kernel
    bash -->|"agents list"| listscript

    user -->|"python -m aios.utils.commands.launch"| python
    python --> argparse
    python -->|"env set/list"| envfile
    python -->|"refresh"| kernel
```

Sources: [install/install.sh:86-438](), [aios/utils/commands/launch.py:1-128](), [aios/utils/__init__.py:20-49]()

The **bash script** at `~/.local/bin/aios` is generated and installed by `install/install.sh` during setup [install/install.sh:86-92](). It handles the full lifecycle (`start`, `stop`, `restart`, `update`, `clean`) using a PID file and direct `uvicorn` invocation [install/install.sh:100-119](). The **Python module** `aios/utils/commands/launch.py` provides a parallel entry point with an `argparse`-based interface for `env` and `refresh` subcommands [aios/utils/commands/launch.py:107-129]().

---

## Key File Locations

| Path | Purpose |
|---|---|
| `~/.aios-1/` | Installation root (`INSTALL_DIR`) |
| `~/.aios-1/server.pid` | PID file for the running uvicorn process |
| `~/.aios-1/.env` | Environment variable store (`ENV_FILE`) |
| `~/.aios-1/server.log` | stdout/stderr from the uvicorn process |
| `~/.aios-1/venv/` | Python virtual environment |
| `~/.aios-1/src/` | Cloned AIOS source repository |
| `~/.local/bin/aios` | The installed `aios` executable |

Sources: [install/install.sh:4-6](), [install/install.sh:89-92]()

---

## Command Reference

### `aios start`

Starts the AIOS kernel server as a background process.

**What it does:**

1. Checks for an existing `server.pid`. If present, exits without starting a second instance [install/install.sh:101-104]().
2. Activates the virtual environment at `~/.aios-1/venv` [install/install.sh:105]().
3. Validates that the Python version is 3.10 or 3.11 [install/install.sh:108-112]().
4. Loads environment variables from `~/.aios-1/.env` via `load_env` [install/install.sh:114]().
5. Runs `nohup uvicorn runtime.kernel:app --reload` with stdout/stderr redirected to `server.log` [install/install.sh:116]().
6. Writes the process PID to `server.pid` [install/install.sh:117]().

**Notes:**
- The server may take up to 60 seconds to fully initialize.
- Default address is `http://localhost:8000`.

Sources: [install/install.sh:100-119]()

---

### `aios stop`

Stops the running AIOS kernel server.

**What it does:**

1. Reads the PID from `server.pid` [install/install.sh:123]().
2. Sends `kill <pid>` to the process [install/install.sh:124]().
3. Removes `server.pid` [install/install.sh:125]().

If no `server.pid` exists, prints a message that the server is not running [install/install.sh:128]().

Sources: [install/install.sh:121-130]()

---

### `aios restart`

Calls `stop`, sleeps 2 seconds, then calls `start`.

Sources: [install/install.sh:132-136]()

---

### `aios update`

Pulls the latest source from the remote repository and reinstalls dependencies.

**Steps:**

1. Stops the server if `server.pid` exists [install/install.sh:142-145]().
2. Checks Python version compatibility [install/install.sh:148-153]().
3. Reads the current Git commit hash [install/install.sh:157]().
4. Runs `git fetch origin` and compares with the remote HEAD [install/install.sh:160-161]().
5. If updates exist: runs `git pull` and `pip install -r requirements.txt` [install/install.sh:172-175]().
6. Removes files that are not part of the kernel distribution like tests, docs, and redundant requirements [install/install.sh:178-187]().
7. Calls `start` to restart the server [install/install.sh:192]().

If already at the latest commit, skips pulling and restarts directly [install/install.sh:163-167]().

Sources: [install/install.sh:138-193]()

---

### `aios clean`

Completely uninstalls AIOS from the system.

**What it does:**

1. Calls `stop` to terminate any running server [install/install.sh:197]().
2. Deactivates the virtual environment if active [install/install.sh:200-202]().
3. Removes the entire `~/.aios-1/` directory [install/install.sh:205]().
4. Removes `~/.local/bin/aios` [install/install.sh:208]().

> **Warning:** This operation cannot be undone. All configuration, environment variables, and cached data are deleted.

Sources: [install/install.sh:195-211]()

---

### `aios refresh`

Reloads the AIOS kernel configuration without a full restart.

**Two implementations exist:**

**Bash implementation** (`~/.local/bin/aios refresh`):
- Requires the server to be running (checks for `server.pid`) [install/install.sh:294-297]().
- Reads `host` and `port` from `config_manager` via a subprocess Python call [install/install.sh:299-300]().
- Posts to `http://<host>:<port>/core/refresh` using `curl` [install/install.sh:302]().

**Python implementation** (`aios/utils/commands/launch.py`, `handle_refresh_command`):
- Calls `config.refresh()` on the `ConfigManager` singleton [aios/utils/commands/launch.py:62]().
- Displays masked API key status [aios/utils/commands/launch.py:70-85]().
- Posts to `http://<host>:<port>/core/refresh` using the `requests` library [aios/utils/commands/launch.py:89-92]().
- Handles `ConnectionError` gracefully if the kernel is not running [aios/utils/commands/launch.py:98-100]().

Sources: [install/install.sh:293-304](), [aios/utils/commands/launch.py:56-105]()

---

### `aios env`

Manages environment variables stored in `~/.aios-1/.env`. Values in this file are loaded into the process environment before the kernel starts.

#### Subcommands

**Diagram: `aios env` Subcommand Dispatch**

```mermaid
flowchart LR
    cmd["aios env"]
    add["env_add()\n(interactive: read name + secret value)"]
    list["env_list()\n(cat ~/.aios-1/.env | sed hide values)"]
    remove["env_remove()\n(interactive: numbered list, sed delete)"]
    envfile["~/.aios-1/.env"]

    cmd -->|"add"| add
    cmd -->|"list"| list
    cmd -->|"remove"| remove

    add --> envfile
    list --> envfile
    remove --> envfile
```

Sources: [install/install.sh:213-278](), [install/install.sh:306-341]()

#### `aios env add`

Interactive prompt (bash only). Reads a variable name and a secret value (input is hidden via `read -s`) [install/install.sh:214-226](). Validates that the name matches `^[A-Za-z_][A-Za-z0-9_]*$` [install/install.sh:219-222](). If the variable already exists, prompts for confirmation before overwriting [install/install.sh:229-238]().

#### `aios env list`

Prints all variable names defined in `~/.aios-1/.env`. Values are masked — only the variable names are shown [install/install.sh:307-316]().

**Python equivalent:** `aios env list` via `aios/utils/commands/launch.py`'s `handle_env_command`, which reads `~/.aios-1/.env` and prints `NAME=****` for each entry [aios/utils/commands/launch.py:18-25](). If the file is empty, it calls `show_available_api_keys` to display the set of recognized key names [aios/utils/commands/launch.py:27]().

#### `aios env set KEY VALUE` *(Python CLI only)*

Sets a single named environment variable non-interactively. Reads the existing file, updates or inserts the key, and writes the result back [aios/utils/commands/launch.py:29-49]().

```bash
aios env set OPENAI_API_KEY sk-...
```

Defined in [aios/utils/commands/launch.py:29-49]().

#### `aios env remove`

Interactive prompt (bash only). Displays a numbered list of all configured variables (values hidden) [install/install.sh:319-328](). Accepts a number, resolves the variable name, and removes it from the file using `sed` [install/install.sh:330-340]().

#### Recognized API Key Names

| Variable | Provider |
|---|---|
| `OPENAI_API_KEY` | OpenAI |
| `GEMINI_API_KEY` | Google Gemini |
| `GROQ_API_KEY` | Groq |
| `HF_AUTH_TOKEN` | HuggingFace authentication |
| `HF_HOME` | HuggingFace model cache directory |

Sources: [aios/utils/commands/launch.py:7-14]()

---

### `aios agents list`

Activates the virtual environment and runs `scripts/list_agents.py` [install/install.sh:343-348](). The script displays:

- **Offline Agents**: Locally installed agents discovered in the user cache directory (via `platformdirs.user_cache_dir("cerebrum")`) [scripts/list_agents.py:23-72]().
- **Online Agents**: Available agents retrieved from the AIOS Foundation server (`https://app.aios.foundation/`) using `AgentManager` [scripts/list_agents.py:74-103]().

Requires an active internet connection to show remote agents.

Sources: [install/install.sh:342-366](), [scripts/list_agents.py:1-156]()

---

## Python Argument Parser

The Python entry point uses `parse_global_args()` from [aios/utils/__init__.py:20-49]() to build an `argparse` parser. The defined subcommands and arguments are:

| Subcommand | Arguments | Description |
|---|---|---|
| `env list` | *(none)* | List configured API keys [aios/utils/__init__.py:29]() |
| `env set` | `key`, `value` | Set a key-value pair [aios/utils/__init__.py:32-34]() |
| `refresh` | *(none)* | Reload config and notify kernel [aios/utils/__init__.py:37]() |
| *(global)* | `--llm_name` | LLM model name [aios/utils/__init__.py:40]() |
| *(global)* | `--max_gpu_memory` | GPU memory limit (JSON) [aios/utils/__init__.py:41]() |
| *(global)* | `--eval_device` | Evaluation device string [aios/utils/__init__.py:42]() |
| *(global)* | `--max_new_tokens` | Max tokens for generation [aios/utils/__init__.py:43]() |
| *(global)* | `--scheduler_log_mode` | `console` or `file` [aios/utils/__init__.py:44]() |
| *(global)* | `--agent_log_mode` | `console` or `file` [aios/utils/__init__.py:45]() |
| *(global)* | `--llm_core_log_mode` | `console` or `file` [aios/utils/__init__.py:46]() |
| *(global)* | `--llm_backend` | `ollama` or `vllm` [aios/utils/__init__.py:47]() |

The global flags are legacy parameters used when running AIOS components directly. For the installed `aios` binary, only `env` and `refresh` subcommands are typically invoked via the wrapper.

Sources: [aios/utils/__init__.py:20-49]()

---

## Command Lifecycle Diagram

**Diagram: `aios start` / `aios stop` process flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant B as "~/.local/bin/aios (bash)"
    participant P as "server.pid"
    participant E as "~/.aios-1/.env"
    participant V as "uvicorn runtime.kernel:app"
    participant L as "server.log"

    U->>B: aios start
    B->>P: check exists?
    alt "PID file exists"
        B->>U: "Server is already running"
    else "No PID file"
        B->>B: source venv/bin/activate
        B->>E: load_env() exports vars
        B->>V: nohup uvicorn ... &
        V->>L: stdout/stderr
        B->>P: write PID
        B->>U: "Server started..."
    end

    U->>B: aios stop
    B->>P: read PID
    B->>V: kill <pid>
    B->>P: rm server.pid
    B->>U: "Server stopped"
```

Sources: [install/install.sh:100-130]()

---

## Quick Reference

```bash
aios start                        # Start kernel (background, logs to server.log)
aios stop                         # Stop running kernel
aios restart                      # stop + start
aios update                       # git pull + pip install + restart
aios clean                        # Full uninstall (irreversible)

aios refresh                      # POST /core/refresh to reload config

aios env add                      # Interactive: add env variable
aios env list                     # List variable names (values hidden)
aios env remove                   # Interactive: remove variable by number
aios env set KEY VALUE            # Non-interactive set (Python CLI)

aios agents list                  # List agents (built-in, cached, remote)
```

---

# Page: Agent Development

# Agent Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/agent.py](aios/hooks/modules/agent.py)
- [aios/hooks/stores/_global.py](aios/hooks/stores/_global.py)
- [aios/hooks/stores/processes.py](aios/hooks/stores/processes.py)
- [aios/hooks/types/__init__.py](aios/hooks/types/__init__.py)
- [aios/memory/context_injector.py](aios/memory/context_injector.py)
- [aios/memory/conversation_extractor.py](aios/memory/conversation_extractor.py)
- [aios/memory/memory_formatter.py](aios/memory/memory_formatter.py)
- [scripts/run_agent.sh](scripts/run_agent.sh)

</details>



This section introduces agent development on AIOS: the Cerebrum SDK relationship, the syscall model, and how agents are packaged, distributed, and executed. AIOS agents operate within a managed environment where resource access is mediated by the kernel via system calls.

| Page | Title | Key Topics |
|------|-------|------------|
| 5.1 | [Agent Factory](#5.1) | `useFactory`, `ThreadPoolExecutor` setup, `AgentManager` integration |
| 5.2 | [Agent Execution](#5.2) | `submitAgent`, `process_id` assignment, `awaitAgentExecution` |
| 5.3 | [Agent Discovery and Management](#5.3) | offline/online agent discovery, `.agent` file format |
| 5.4 | [Agent Framework Integration](#5.4) | Cerebrum SDK APIs mapped to kernel endpoints |

## What is an AIOS Agent?

An AIOS agent is a Python class packaged under an `author/name` namespace. It is loaded by `AgentManager` (from `cerebrum.manager.agent`), instantiated, and executed by calling its `run(task)` method inside a `ThreadPoolExecutor`. Agents communicate with the AIOS Kernel over HTTP using the Cerebrum SDK's syscall APIs.

**Agent component model (code entities):**

```mermaid
flowchart TD
    subgraph "aios/hooks/modules/agent.py"
        useFactory["useFactory()"] --> submitAgent["submitAgent()"]
        useFactory --> awaitAgentExecution["awaitAgentExecution()"]
        submitAgent --> run_agent["run_agent(agent_name, task)"]
        run_agent --> AgentManager["AgentManager\n(cerebrum.manager.agent)"]
        AgentManager --> download_agent["manager.download_agent(author, name)"]
        AgentManager --> load_agent["manager.load_agent(author, name, version)"]
        load_agent --> agent_class["agent_class(agent_name)"]
        agent_class --> run["agent.run(task)"]
    end
    subgraph "aios/hooks/stores/processes.py"
        AGENT_PROCESSES["AGENT_PROCESSES: dict[str, Future]"]
        addProcess["addProcess(Future, process_id)"]
    end
    submitAgent --> addProcess
    addProcess --> AGENT_PROCESSES
```

Sources: [aios/hooks/modules/agent.py:15-114](), [aios/hooks/stores/processes.py:1-13]()

## Agent Execution Flow

When an agent is submitted for execution, it follows a specific flow through the AIOS system, involving asynchronous execution via `concurrent.futures.Future` objects.

```mermaid
sequenceDiagram
    participant Client as "Client"
    participant API as "HTTP API"
    participant Factory as "useFactory()"
    participant Submit as "submitAgent()"
    participant ThreadPool as "ThreadPoolExecutor"
    participant Manager as "AgentManager"
    participant Store as "ProcessStore.AGENT_PROCESSES"
    participant Agent as "agent_class.run(task)"
    
    Client->>API: POST /agents/submit
    API->>Factory: Initialize with FactoryParams
    Factory->>Submit: Call with AgentSubmitDeclaration
    Submit->>Manager: download_agent(author, name)
    Manager-->>Submit: Return agent_class & config
    Submit->>ThreadPool: thread_pool.submit(run_agent, agent_name, task)
    ThreadPool->>Agent: Execute agent.run(task)
    Submit->>Store: addProcess(Future, process_id)
    Submit-->>API: Return process_id
    API-->>Client: Return process_id
    
    Note over Client,API: Later checking result
    Client->>API: GET /agents/{process_id}/status
    API->>Factory: awaitAgentExecution(process_id)
    Factory->>Store: Get Future from AGENT_PROCESSES[process_id]
    Store-->>Factory: Return Future
    Factory->>Factory: Check future.done()
    alt Future is done
        Factory->>ThreadPool: future.result()
        ThreadPool-->>Factory: Return execution result
    else Future still running
        Factory-->>API: Return None
    end
    Factory-->>API: Return result
    API-->>Client: Return result
```

Sources: [aios/hooks/modules/agent.py:15-114](), [aios/hooks/modules/agent.py:64-79](), [aios/hooks/modules/agent.py:81-112](), [aios/hooks/stores/processes.py:1-13](), [scripts/run_agent.sh:37-44]()

## Developing an Agent

### Agent Structure

An AIOS agent consists of a Python class that implements the `run(task)` interface and a configuration file. The `AgentManager` handles the resolution of these components from the AIOS Foundation repository.

**Type system for agent submission (code entities):**

```mermaid
classDiagram
    class AgentManager {
        +download_agent(author, name) "Tuple[str, str, str]"
        +load_agent(author, name, version) "Tuple[Class, Dict]"
    }
    class FactoryParams {
        +max_workers: int
        +log_mode: str
    }
    class AgentSubmitDeclaration {
        +agent_name: str
        +task_input: Any
    }
    class useFactory {
        +thread_pool: ThreadPoolExecutor
        +manager: AgentManager
        +submitAgent(AgentSubmitDeclaration) int
        +awaitAgentExecution(str) "Dict[str, Any]"
    }
    class ProcessStore {
        +AGENT_PROCESSES: "dict[str, Future]"
        +addProcess(Future, str) None
        +clearProcesses() None
    }
    FactoryParams --> useFactory : "validates via @validate"
    useFactory --> AgentManager : instantiates
    useFactory --> ProcessStore : reads/writes
    AgentSubmitDeclaration --> useFactory : "passed to submitAgent"
```

Sources: [aios/hooks/modules/agent.py:5-6](), [aios/hooks/modules/agent.py:14-17](), [aios/hooks/modules/agent.py:23-24](), [aios/hooks/stores/processes.py:1-13]()

### Agent Submission and Execution

Agents can be submitted for execution using the HTTP API or the `run-agent` CLI. The kernel generates a unique 6-digit `process_id` for every submission.

#### Command Line Example:

```bash
run-agent \
    --llm_name gemini-1.5-flash \
    --llm_backend google \
    --agent_name_or_path demo_author/demo_agent \
    --task "Tell me what is core idea of AIOS" \
    --aios_kernel_url http://localhost:8000
```

The CLI supports various backends including `openai`, `google`, `vllm`, and `ollama`.

Sources: [scripts/run_agent.sh:1-34](), [aios/hooks/modules/agent.py:71-73]()

## Agent Resource Access

Agents access kernel resources through the Cerebrum SDK, which triggers system calls. The `useSysCall` hook provides the `send_request` transport layer.

| Resource | Description | Access Method |
|----------|-------------|---------------|
| **LLM** | Text generation and reasoning | `LLMSyscall` via `global_llm_req_queue` |
| **Memory** | Semantic retrieval and storage | `MemorySyscall` via `global_memory_req_queue` |
| **Storage** | File system operations | `StorageSyscall` via `global_storage_req_queue` |
| **Tools** | External tool execution | `ToolSyscall` via `global_tool_req_queue` |

### System Call Flow

```mermaid
flowchart TD
    subgraph "Agent Resource Access Flow"
        AgentCode["agent_class.run(task)"] --> |Uses| SDK["Cerebrum SDK"]
        SDK --> |Calls| UseSysCall["useSysCall()"]
        UseSysCall --> |Returns| SendRequest["send_request function"]
        
        SendRequest --> |Creates| LLMSyscall["LLMSyscall"]
        SendRequest --> |Creates| MemorySyscall["MemorySyscall"]
        SendRequest --> |Creates| StorageSyscall["StorageSyscall"]
        SendRequest --> |Creates| ToolSyscall["ToolSyscall"]
        
        LLMSyscall --> |Queued in| LLMQueue["global_llm_req_queue"]
        MemorySyscall --> |Queued in| MemoryQueue["global_memory_req_queue"]
        StorageSyscall --> |Queued in| StorageQueue["global_storage_req_queue"]
        ToolSyscall --> |Queued in| ToolQueue["global_tool_req_queue"]
        
        LLMQueue --> |Processed by| SyscallExecutor["SyscallExecutor"]
        MemoryQueue --> |Processed by| SyscallExecutor
        StorageQueue --> |Processed by| SyscallExecutor
        ToolQueue --> |Processed by| SyscallExecutor
    end
```

Sources: [aios/hooks/modules/agent.py:4](), [aios/hooks/modules/agent.py:21](), [aios/hooks/stores/_global.py:11-37]()

## Personalization Pipeline

AIOS provides automatic memory injection and extraction for agents to enable personalized interactions without manual state management by the agent developer.

- **ContextInjector**: Automatically retrieves relevant memories (profile, task context, previous conversations) and injects them into the LLM prompt as system messages. [aios/memory/context_injector.py:22-30]()
- **ConversationExtractor**: Asynchronously extracts user-assistant turns from LLM calls and persists them as memories in a background thread. [aios/memory/conversation_extractor.py:18-24]()
- **MemoryFormatter**: Converts structured JSON memories into natural language sentences (e.g., "User profile: Their name is Alice.") before injection. [aios/memory/memory_formatter.py:158-171]()

Sources: [aios/memory/context_injector.py:56-60](), [aios/memory/conversation_extractor.py:43-49](), [aios/memory/memory_formatter.py:1-14]()

## Agent Factory Implementation

The `useFactory` hook in `aios/hooks/modules/agent.py` is the central mechanism for agent lifecycle management. It initializes the `AgentManager` with the AIOS Foundation URL and sets up the `ThreadPoolExecutor` for concurrent agent execution.

```python
@validate(FactoryParams)
def useFactory(params: FactoryParams):
    thread_pool = ThreadPoolExecutor(max_workers=params.max_workers)
    manager = AgentManager('https://app.aios.foundation')
    # ... returns submitAgent and awaitAgentExecution
```

Sources: [aios/hooks/modules/agent.py:15-19](), [aios/hooks/stores/processes.py:1-13]()

For more details on specific aspects of agent development, see:
- [Agent Factory](#5.1) for details on `useFactory` and process management.
- [Agent Execution](#5.2) for the HTTP lifecycle of agent submission.
- [Agent Discovery and Management](#5.3) for how agents are resolved from the Foundation.
- [Agent Framework Integration](#5.4) for details on SDK-to-Kernel syscall mapping.

---

# Page: Agent Factory

# Agent Factory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/agent.py](aios/hooks/modules/agent.py)
- [aios/hooks/stores/_global.py](aios/hooks/stores/_global.py)
- [aios/hooks/stores/processes.py](aios/hooks/stores/processes.py)
- [aios/hooks/types/__init__.py](aios/hooks/types/__init__.py)
- [aios/memory/context_injector.py](aios/memory/context_injector.py)
- [aios/memory/conversation_extractor.py](aios/memory/conversation_extractor.py)
- [aios/memory/memory_formatter.py](aios/memory/memory_formatter.py)
- [scripts/run_agent.sh](scripts/run_agent.sh)

</details>



## Purpose and Scope

The Agent Factory is a core component of AIOS that provides functionality for creating, submitting, and managing agent executions. It serves as the interface between client applications and the agent execution environment, handling the lifecycle of agent processes from submission to completion. The Agent Factory is responsible for agent discovery, downloading, loading, and orchestrating their execution within the AIOS environment.

For information about the detailed execution process of agents, see [Agent Execution](5.2).

## Architecture and Components

The Agent Factory consists of several key components that work together to manage agent lifecycles:

**Natural Language to Code Entity Mapping: Factory System**
```mermaid
graph TD
    subgraph "Agent Factory System"
        useFactory["useFactory(FactoryParams)"] --> |"Returns"| submitAgent["submitAgent()"]
        useFactory --> |"Returns"| awaitExecution["awaitAgentExecution()"]
        
        submitAgent --> |"Creates task in"| ThreadPool["ThreadPoolExecutor"]
        ThreadPool --> |"Executes"| runAgent["run_agent()"]
        
        submitAgent --> |"Generates & stores"| processId["process_id (randint)"]
        processId --> |"Stored in"| ProcessStore["ProcessStore.AGENT_PROCESSES"]
        
        awaitExecution --> |"Retrieves Future by ID"| ProcessStore
        ProcessStore --> |"Returns result if done"| awaitExecution
        
        runAgent --> |"Uses"| AgentManager["AgentManager"]
        AgentManager --> |"download_agent()"| downloadAgent["manager.download_agent()"]
        AgentManager --> |"load_agent()"| loadAgent["manager.load_agent()"]
        
        runAgent --> |"Creates instance"| AgentInstance["Agent Class Instance"]
        AgentInstance --> |"Executes"| AgentRun["agent.run(task)"]
    end
    
    Client["Client Application"] --> |"POST /agents/submit"| submitAgent
    Client --> |"GET /agents/{id}/status"| awaitExecution
```

### Key Components:

1.  **`useFactory`**: Function that initializes the agent factory environment with a `ThreadPoolExecutor`, returning submission and monitoring functions [aios/hooks/modules/agent.py:15-18]().
2.  **`submitAgent`**: Function that handles agent submission for execution and generates a unique process ID [aios/hooks/modules/agent.py:24-33]().
3.  **`awaitAgentExecution`**: Function that checks status and retrieves results from agent executions [aios/hooks/modules/agent.py:81-93]().
4.  **`ThreadPoolExecutor`**: Manages concurrent execution of multiple agents with configurable `max_workers` [aios/hooks/modules/agent.py:18-18]().
5.  **`AgentManager`**: Handles downloading and loading agent code and configurations from `https://app.aios.foundation` [aios/hooks/modules/agent.py:19-19]().
6.  **`ProcessStore`**: Store that maintains references to running agent processes via their unique IDs in the `AGENT_PROCESSES` dictionary [aios/hooks/stores/processes.py:3-14]().

**Sources:**
*   [aios/hooks/modules/agent.py:15-114]()
*   [aios/hooks/stores/processes.py:1-14]()

## Agent Submission and Execution Flow

The following sequence diagram illustrates the complete flow of agent submission and execution:

**Execution Lifecycle Sequence**
```mermaid
sequenceDiagram
    participant Client as "Client"
    participant Factory as "useFactory(FactoryParams)"
    participant Submit as "submitAgent(AgentSubmitDeclaration)"
    participant ThreadPool as "ThreadPoolExecutor"
    participant Manager as "AgentManager"
    participant Store as "ProcessStore.AGENT_PROCESSES"
    participant Agent as "Agent Instance"
    participant SysCall as "useSysCall()"
    
    Client->>Factory: Call useFactory(params)
    Factory->>SysCall: Initialize syscall functionality
    Factory->>Manager: Initialize AgentManager('https://app.aios.foundation')
    Factory-->>Client: Return submitAgent, awaitAgentExecution
    
    Client->>Submit: submitAgent({agent_name, task_input})
    Submit->>ThreadPool: Submit run_agent function
    
    ThreadPool->>Manager: download_agent(author, name)
    Manager-->>ThreadPool: Return author, name, version
    
    ThreadPool->>Manager: load_agent(author, name, version)
    Manager-->>ThreadPool: Return agent_class, config
    
    ThreadPool->>Agent: Create agent instance
    ThreadPool->>Agent: agent.run(task)
    
    Submit->>Submit: Generate random process_id (randint)
    Submit->>Store: Store Future with process_id via addProcess()
    Submit-->>Client: Return process_id
    
    Client->>Factory: awaitAgentExecution(process_id)
    Factory->>Store: Get Future by process_id
    Store-->>Factory: Return Future
    
    alt Future is done
        Factory->>ThreadPool: Get result via future.result()
        ThreadPool-->>Factory: Return execution result
        Factory-->>Client: Return result
    else Future is not done
        Factory-->>Client: Return None (still running)
    end
```

**Sources:**
*   [aios/hooks/modules/agent.py:15-22]()
*   [aios/hooks/modules/agent.py:24-79]()
*   [aios/hooks/modules/agent.py:81-114]()

## Using the Agent Factory

The Agent Factory can be used in two ways:

### 1. Programmatic Usage via the Hook

Call `useFactory` with a `FactoryParams` instance (specifying `max_workers`) to receive two closures: `submitAgent` and `awaitAgentExecution` [aios/hooks/modules/agent.py:15-17](). Pass an `AgentSubmitDeclaration` (with `agent_name` in `author/name` format and `task_input`) to `submitAgent` to receive a numeric `process_id` [aios/hooks/modules/agent.py:24-79](). Poll `awaitAgentExecution(process_id)` to retrieve the result; it returns `None` while the future is still running [aios/hooks/modules/agent.py:110-111]().

### 2. HTTP API Usage

Agents can also be submitted directly through the kernel's REST API. Submit a job via `POST /agents/submit` with `agent_id` and `agent_config` fields, then poll `GET /agents/{process_id}/status` to check completion [scripts/run_agent.sh:37-46](). See page [5.2]() for the full endpoint documentation.

**Sources:**
*   [aios/hooks/modules/agent.py:15-22]()
*   [scripts/run_agent.sh:37-46]()

## Process Management

The Agent Factory uses a process store to track running agent executions:

```mermaid
graph TD
    subgraph "ProcessStore (aios/hooks/stores/processes.py)"
        AGENT_PROCESSES["AGENT_PROCESSES: dict[str, Future]"]
        ProcessFuture1["Process ID 1: Future"]
        ProcessFuture2["Process ID 2: Future"]
        ProcessFuture3["Process ID 3: Future"]
        
        AGENT_PROCESSES --> ProcessFuture1
        AGENT_PROCESSES --> ProcessFuture2
        AGENT_PROCESSES --> ProcessFuture3
    end
    
    addProcess["addProcess(p, pi)"] --> |"Adds to"| AGENT_PROCESSES
    clearProcesses["clearProcesses()"] --> |"Clears"| AGENT_PROCESSES
    
    awaitAgentExecution["awaitAgentExecution(process_id)"] --> |"Retrieves from"| AGENT_PROCESSES
    AGENT_PROCESSES --> |"Returns Future"| Result["future.result()"]
```

Each agent execution is assigned a unique process ID (a random number between 100,000 and 999,999) that is used to identify and track the execution [aios/hooks/modules/agent.py:71-73](). The process store maintains a dictionary mapping process IDs to their corresponding `Future` objects, which represent the asynchronous execution [aios/hooks/stores/processes.py:3-9]().

**Sources:**
*   [aios/hooks/stores/processes.py:1-14]()
*   [aios/hooks/modules/agent.py:71-75]()

## Agent Loading and Execution

When an agent is submitted for execution, the Agent Factory follows these steps:

1.  **Agent Download**: The agent code is downloaded from the AIOS foundation repository using `manager.download_agent(author, name)` [aios/hooks/modules/agent.py:41-44]().
2.  **Agent Loading**: The agent class and configuration are loaded using `manager.load_agent(author, name, version)` [aios/hooks/modules/agent.py:45]().
3.  **Agent Instantiation**: An instance of the agent class is created: `agent = agent_class(agent_name)` [aios/hooks/modules/agent.py:56]().
4.  **Task Execution**: The agent's `run` method is called: `agent.run(task)` [aios/hooks/modules/agent.py:60]().

This process is handled by the `run_agent` internal function within the `submitAgent` closure [aios/hooks/modules/agent.py:34-60]().

**Sources:**
*   [aios/hooks/modules/agent.py:34-60]()

## Error Handling

The Agent Factory includes error handling mechanisms for various scenarios:

1.  **Agent Not Found**: If the agent cannot be found or downloaded, an exception is raised with `"Agent not found"` [aios/hooks/modules/agent.py:48-49]().
2.  **Execution Failures**: If an agent execution fails, the error is caught within `awaitAgentExecution` and propagated back to the client [aios/hooks/modules/agent.py:106-108]().
3.  **Process ID Not Found**: If a process ID is requested that doesn't exist in the `AGENT_PROCESSES` store, a `ValueError` is raised [aios/hooks/modules/agent.py:97-98]().

**Sources:**
*   [aios/hooks/modules/agent.py:48-49]()
*   [aios/hooks/modules/agent.py:95-112]()

## CLI Agent Submission

The `run-agent` CLI command (from the Cerebrum SDK) provides a convenient way to submit agents without writing code. It wraps the `POST /agents/submit` HTTP call. The key flags are:

| Flag | Description | Example Value |
|---|---|---|
| `--llm_name` | LLM model identifier | `gemini-1.5-flash`, `gpt-4o-mini`, `llama3:8b` |
| `--llm_backend` | Backend provider | `google`, `openai`, `ollama`, `vllm` |
| `--agent_name_or_path` | Agent in `author/name` format | `demo_author/demo_agent` |
| `--task` | Natural language task string | `"Tell me what is core idea of AIOS"` |
| `--aios_kernel_url` | Running kernel endpoint | `http://localhost:8000` |

For vLLM, the vLLM inference server must be started separately before invoking `run-agent`. For Ollama, the model must be pulled and `ollama serve` must be running [scripts/run_agent.sh:18-34]().

**Sources:**
*   [scripts/run_agent.sh:1-34]()

## Integration with AIOS Components

The Agent Factory integrates with other AIOS components to create a complete agent execution environment:

**System Integration Overview**
```mermaid
graph TD
    subgraph "AIOS System"
        AF["Agent Factory (useFactory)"]
        Syscall["SyscallExecutor (useSysCall)"]
        Kernel["AIOS Kernel"]
        
        subgraph "Resource Queues (aios/hooks/stores/_global.py)"
            LLMQueue["global_llm_req_queue"]
            MemQueue["global_memory_req_queue"]
            StoQueue["global_storage_req_queue"]
            ToolQueue["global_tool_req_queue"]
        end
    end
    
    Client["Client"] -->|"submitAgent()"| AF
    AF -->|"useSysCall()"| Syscall
    Syscall -->|"Route Requests"| LLMQueue
    Syscall -->|"Route Requests"| MemQueue
    
    AF -->|"ThreadPoolExecutor.submit(run_agent)"| AgentInstance["Agent Class Instance"]
    AgentInstance -->|"Make System Calls"| Syscall
    AgentInstance -->|"Return Result"| AF
    AF -->|"Return Result via awaitAgentExecution"| Client
    
    AF -->|"Stores Future in"| ProcessStore["ProcessStore.AGENT_PROCESSES"]
    Client -->|"Check Status via awaitAgentExecution"| ProcessStore
```

**Sources:**
*   [aios/hooks/modules/agent.py:15-21]()
*   [aios/hooks/stores/_global.py:11-37]()

## Summary

The Agent Factory is a crucial component of AIOS that manages the creation, submission, and lifecycle of agent executions. It provides a flexible interface for submitting agents and retrieving their results, supporting both programmatic and API-based interactions. Through the Agent Factory, AIOS enables dynamic agent creation and execution, allowing clients to leverage various agent implementations with different LLM backends to perform a wide range of tasks.

---

# Page: Agent Execution

# Agent Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/modules/agent.py](aios/hooks/modules/agent.py)
- [aios/memory/context_injector.py](aios/memory/context_injector.py)
- [aios/memory/conversation_extractor.py](aios/memory/conversation_extractor.py)
- [aios/memory/memory_formatter.py](aios/memory/memory_formatter.py)
- [runtime/launch.py](runtime/launch.py)
- [scripts/launch_sglang.sh](scripts/launch_sglang.sh)
- [scripts/launch_vllm.sh](scripts/launch_vllm.sh)

</details>



This page documents the full agent execution lifecycle within the AIOS (AI Operating System) kernel. It covers how agents are submitted via the FastAPI server, assigned process identifiers, executed asynchronously in a thread pool, and how their status is monitored.

## Overview of Agent Execution Flow

Agent execution in AIOS is managed by the **Agent Factory** and the **Process Store**. The kernel acts as a central coordinator that receives submission requests and dispatches them to an internal thread pool.

**End-to-end agent execution and status check flow:**

```mermaid
flowchart TD
    Client["Client (HTTP)"] -->|"POST /agents/submit"| SubmitEndpoint["runtime/launch.py: submit_agent()"]
    SubmitEndpoint -->|"active_components[factory][submit](agent_name, task)"| submitAgent["aios/hooks/modules/agent.py: submitAgent()"]
    submitAgent -->|"thread_pool.submit(run_agent, ...)"| ThreadPool["ThreadPoolExecutor"]
    submitAgent -->|"ProcessStore.addProcess(future, process_id)"| ProcessStore["aios/hooks/stores/processes.py: AGENT_PROCESSES"]
    SubmitEndpoint -->|"save_agent_process_info()"| ProcDir["proc/{execution_id}.json"]
    SubmitEndpoint -->|"return execution_id"| Client

    ThreadPool -->|"run_agent(agent_name, task)"| AgentMgr["cerebrum/manager/agent.py: AgentManager.download_agent()"]
    AgentMgr --> LoadAgent["AgentManager.load_agent()"]
    LoadAgent --> AgentInst["agent_class(agent_name).run(task)"]
    AgentInst -->|"useSysCall()"| SyscallExec["aios/syscall/syscall.py: SyscallExecutor.execute_request()"]
    SyscallExec --> Queues["Global Request Queues"]
    Queues --> Scheduler["aios/scheduler/base.py: BaseScheduler"]
    Scheduler --> Resources["LLMAdapter / MemoryManager / StorageManager / ToolManager"]
    Resources --> AgentInst
    AgentInst -->|"result stored in Future"| ProcessStore

    Client -->|"GET /agents/{execution_id}/status"| StatusEndpoint["runtime/launch.py: get_agent_status()"]
    StatusEndpoint -->|"active_components[factory][await](execution_id)"| awaitExec["aios/hooks/modules/agent.py: awaitAgentExecution()"]
    awaitExec --> ProcessStore
    ProcessStore -->|"future.result() if done"| StatusEndpoint
    StatusEndpoint -->|"update_agent_process_status()"| ProcDir
    StatusEndpoint --> Client
```

Sources:
- [aios/hooks/modules/agent.py:14-112]()
- [runtime/launch.py:533-622]()
- [aios/hooks/stores/processes.py:1-14]()

## Agent Submission Process

### API Endpoint and Request Format
Agents are submitted via the `POST /agents/submit` endpoint. The request body is validated against the `AgentSubmit` Pydantic model [runtime/launch.py:114-117]().

```json
{
  "agent_id": "author/agent_name",
  "agent_config": {
    "task": "Your task description here"
  }
}
```

### The submitAgent Function
The submission logic is handled by `submitAgent`, which is returned by the `useFactory` hook [aios/hooks/modules/agent.py:15-114]().

1. **Process ID Assignment**: A unique integer `process_id` is generated using `randint(100000, 999999)` [aios/hooks/modules/agent.py:71-73]().
2. **Async Dispatch**: The internal `run_agent` closure is submitted to a `ThreadPoolExecutor` [aios/hooks/modules/agent.py:64-68]().
3. **Registration**: The resulting `Future` object is stored in the `ProcessStore.AGENT_PROCESSES` dictionary, keyed by the `process_id` [aios/hooks/modules/agent.py:75]().
4. **Persistence**: The kernel writes metadata about the submission to a JSON file in the `proc/` directory [runtime/launch.py:566-572]().

**Submission sequence diagram:**

```mermaid
sequenceDiagram
    participant Client
    participant SubmitEndpoint as "POST /agents/submit (launch.py)"
    participant submitAgent as "submitAgent() (agent.py)"
    participant ThreadPool as "ThreadPoolExecutor"
    participant AgentMgr as "AgentManager"
    participant ProcessStore as "ProcessStore.AGENT_PROCESSES"
    
    Client->>SubmitEndpoint: "POST /agents/submit"
    SubmitEndpoint->>submitAgent: "active_components[factory][submit](agent_name, task_input)"
    submitAgent->>submitAgent: "randint() → process_id"
    submitAgent->>ThreadPool: "thread_pool.submit(run_agent, ...)"
    submitAgent->>ProcessStore: "addProcess(future, process_id)"
    submitAgent-->>SubmitEndpoint: "return process_id"
    SubmitEndpoint-->>Client: "{status: 'success', execution_id: process_id}"
    
    note over ThreadPool,AgentMgr: "Async thread execution"
    ThreadPool->>AgentMgr: "manager.download_agent(author, name)"
    AgentMgr->>AgentMgr: "manager.load_agent(author, name, version)"
    AgentMgr-->>ThreadPool: "agent_class, config"
    ThreadPool->>ThreadPool: "agent_class(agent_name).run(task)"
```

Sources:
- [aios/hooks/modules/agent.py:24-79]()
- [runtime/launch.py:533-574]()

## Agent Execution Implementation

### The Agent Factory
The `useFactory` function initializes the execution environment, including the `ThreadPoolExecutor` and the `AgentManager` which points to the AIOS Foundation agent repository [aios/hooks/modules/agent.py:18-19]().

```mermaid
classDiagram
    class useFactory["useFactory() (agent.py:15)"] {
        +ThreadPoolExecutor thread_pool
        +AgentManager manager
        +returns submitAgent
        +returns awaitAgentExecution
    }
    
    class submitAgent["submitAgent() (agent.py:24)"] {
        +run_agent(agent_name, task)
        +randint(100000, 999999) → process_id
        +ProcessStore.addProcess(future, process_id)
        +return process_id
    }
    
    class awaitAgentExecution["awaitAgentExecution() (agent.py:81)"] {
        +ProcessStore.AGENT_PROCESSES.get(process_id)
        +future.done() → bool
        +future.result() → result
    }
    
    useFactory --> submitAgent : "returns"
    useFactory --> awaitAgentExecution : "returns"
    submitAgent --> ThreadPoolExecutor : "submit(run_agent)"
```

### Execution Thread (run_agent)
The `run_agent` closure [aios/hooks/modules/agent.py:34-60]() executes in a background thread:
1. **Download**: It uses `AgentManager.download_agent` to fetch the agent code from `app.aios.foundation` [aios/hooks/modules/agent.py:41-44]().
2. **Load**: It calls `manager.load_agent` to dynamically import the agent class and its configuration [aios/hooks/modules/agent.py:45]().
3. **Instantiate**: It creates an instance of the `agent_class` [aios/hooks/modules/agent.py:56]().
4. **Run**: It invokes `agent.run(task)`, which initiates the agent's logic and subsequent system calls [aios/hooks/modules/agent.py:60]().

Sources:
- [aios/hooks/modules/agent.py:34-60]()
- [aios/hooks/modules/agent.py:18-19]()

## Monitoring and Awaiting Execution

### The awaitAgentExecution Function
The `awaitAgentExecution` function [aios/hooks/modules/agent.py:81-112]() allows the kernel to check the progress of an asynchronous agent thread:
- **Case 1 (Running)**: If `future.done()` is `False`, it returns `None` [aios/hooks/modules/agent.py:111]().
- **Case 2 (Completed)**: If `future.done()` is `True`, it returns `future.result()` [aios/hooks/modules/agent.py:103-105]().
- **Case 3 (Failed)**: If the future contains an exception, it is raised [aios/hooks/modules/agent.py:108]().

### Status Endpoint
The kernel exposes `GET /agents/{id}/status` [runtime/launch.py:576-622](). This endpoint:
1. Retrieves the execution ID from the URL path.
2. Calls `active_components["factory"]["await"](execution_id)`.
3. If a result is returned, it updates the local `proc/` status file to "completed" [runtime/launch.py:600-608]().
4. Returns a JSON response containing the current status and the result (if available).

Sources:
- [aios/hooks/modules/agent.py:81-112]()
- [runtime/launch.py:576-622]()

## System Call Integration
During `agent.run(task)`, agents use the `useSysCall` hook to communicate with the kernel [aios/syscall/syscall.py:22](). Every LLM, Memory, Storage, or Tool request is converted into a syscall object and placed in the global request queues managed by the `SyscallExecutor` [aios/syscall/syscall.py:67-152]().

The `SyscallExecutor.execute_request` method blocks the agent's execution thread until the scheduler processes the request and sets the syscall's completion event [aios/syscall/syscall.py:632-702]().

Sources:
- [aios/syscall/syscall.py:67-152]()
- [aios/syscall/syscall.py:632-702]()
- [aios/hooks/modules/agent.py:21]()

---

# Page: Agent Discovery and Management

# Agent Discovery and Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/hooks/stores/_global.py](aios/hooks/stores/_global.py)
- [aios/hooks/stores/processes.py](aios/hooks/stores/processes.py)
- [aios/hooks/types/__init__.py](aios/hooks/types/__init__.py)
- [scripts/README.md](scripts/README.md)
- [scripts/list_agents.py](scripts/list_agents.py)
- [scripts/run_agent.sh](scripts/run_agent.sh)

</details>



## Purpose and Scope

This document explains the Agent Discovery and Management system in AIOS, which enables users to discover, list, download, and load AI agents from the AIOS ecosystem. The system provides functionality to:

1.  List locally installed (offline) agents from the user's cache.
2.  Discover remotely available (online) agents from the AIOS Foundation server.
3.  Manage agent versioning and parsing.
4.  Load downloaded agents for execution within the kernel environment.

For information about executing agents, see [Agent Execution](5.2), and for details on the agent factory system, see [Agent Factory](5.1).

## System Overview

The Agent Discovery and Management system consists of three primary components:

1.  **Agent Discovery**: Identifies locally installed and remotely available agents via `scripts/list_agents.py` [scripts/list_agents.py:1-3]().
2.  **AgentManager Interface**: Provides programmatic access to the AIOS Foundation for listing, downloading, and loading agents [scripts/list_agents.py:9]().
3.  **Local Cache**: Uses `platformdirs.user_cache_dir("cerebrum")` to store and organize downloaded agent files [scripts/list_agents.py:56]().

| Component | Primary Class/Module | Responsibility |
| :--- | :--- | :--- |
| Discovery Script | `scripts/list_agents.py` | CLI tool for listing offline and online agents [scripts/list_agents.py:105-112]() |
| Agent Manager | `cerebrum.manager.agent.AgentManager` | Interface for hub operations [scripts/list_agents.py:9]() |
| Agent Hub | `https://app.aios.foundation/` | Remote repository hosting agents [scripts/list_agents.py:85]() |
| Local Cache | `platformdirs.user_cache_dir("cerebrum")` | Local storage for `.agent` files [scripts/list_agents.py:56]() |

Sources: [scripts/list_agents.py:1-112](), [scripts/README.md:3-5]()

### Agent Discovery and Management Flow

**Agent Discovery and Management: Code Entity Map**

```mermaid
flowchart TD
    subgraph "scripts/list_agents.py"
        ListScript["main()"]
        GetOffline["get_offline_agents()"]
        GetOnline["get_online_agents()"]
        ParseVersion["parse_version_from_filename()"]
        ListScript --> GetOffline
        ListScript --> GetOnline
        GetOffline --> ParseVersion
    end

    subgraph "aios/hooks/modules/agent.py"
        Factory["useFactory()"]
        Submit["submitAgent()"]
        RunAgent["run_agent() inner func"]
        Factory --> Submit
        Submit --> RunAgent
    end

    subgraph "cerebrum.manager.agent"
        AM["AgentManager"]
        AMDownload["AgentManager.download_agent()"]
        AMLoad["AgentManager.load_agent()"]
        AMList["AgentManager.list_available_agents()"]
        AM --> AMDownload
        AM --> AMLoad
        AM --> AMList
    end

    CacheDir["platformdirs.user_cache_dir('cerebrum')"]
    Hub["https://app.aios.foundation"]

    GetOffline --> CacheDir
    GetOnline --> AMList
    AMList --> Hub
    RunAgent --> AMDownload
    AMDownload --> Hub
    AMDownload --> CacheDir
    RunAgent --> AMLoad
    AMLoad --> CacheDir
```

Sources: [scripts/list_agents.py:23-103](), [aios/hooks/modules/agent.py:19-60]()

## AgentManager Interface

The `AgentManager` class is the central programmatic interface for all agent operations. It connects the local AIOS environment to the remote AIOS Foundation.

### AgentManager Usage in Discovery

In `scripts/list_agents.py`, the `AgentManager` is used to query the foundation server for available agents:

```python
manager = AgentManager("https://app.aios.foundation/")
agent_list = manager.list_available_agents()
```

Sources: [scripts/list_agents.py:85-86]()

### AgentManager Methods

| Method | Description | Source |
| :--- | :--- | :--- |
| `list_available_agents()` | Retrieves metadata for all agents on the AIOS Foundation server. | [scripts/list_agents.py:86]() |
| `download_agent(author, name)` | Fetches the agent package and saves it to the local cache. | [aios/hooks/modules/agent.py:41]() |
| `load_agent(author, name, version)` | Loads the agent class and configuration into the runtime. | [aios/hooks/modules/agent.py:45]() |

## Offline Agent Discovery

Offline discovery scans the local filesystem to identify agents that have already been downloaded and are ready for immediate execution.

### Discovery Logic

The `get_offline_agents()` function performs the following steps:
1.  Locates the cache directory via `platformdirs.user_cache_dir("cerebrum")` [scripts/list_agents.py:56]().
2.  Iterates through author-named directories [scripts/list_agents.py:58-59]().
3.  Iterates through agent-named subdirectories [scripts/list_agents.py:60-61]().
4.  Identifies versioned files matching the `*.agent` glob pattern [scripts/list_agents.py:64]().
5.  Parses versions and sorts them according to semantic versioning logic [scripts/list_agents.py:65-68]().

### Local Cache Structure

Agents are stored in a hierarchical directory structure:

```text
~/.cache/cerebrum/ (User Cache)
└── {author_name}/
    └── {agent_name}/
        ├── agent_1.0.0.agent
        ├── agent_1.1.0.agent
        └── agent_2.0.0.agent
```

Sources: [scripts/list_agents.py:54-72]()

## Online Agent Discovery

Online discovery allows users to see what agents are available for installation from the global AIOS community.

### Online Data Flow

The `get_online_agents()` function retrieves remote data:
1.  Queries the foundation server via `AgentManager.list_available_agents()` [scripts/list_agents.py:85-86]().
2.  Iterates through the returned metadata [scripts/list_agents.py:87]().
3.  Parses the full agent path (e.g., `author/name/version`) to separate the ID from the version [scripts/list_agents.py:89-90]().
4.  Aggregates multiple versions under a single agent ID [scripts/list_agents.py:91-94]().

**`get_online_agents()` Logic Flow**

```mermaid
flowchart TD
    Start["get_online_agents()"] --> CreateManager["AgentManager('https://app.aios.foundation/')"]
    CreateManager --> ListCall["manager.list_available_agents()"]
    ListCall --> ReceiveData["list of agent_info dicts, each with 'agent' key"]
    ReceiveData --> ParseLoop["for agent_info in agent_list"]
    ParseLoop --> ExtractPath["full_path = agent_info['agent']"]
    ExtractPath --> SplitPath["agent_path, version = full_path.rsplit('/', 1)"]
    SplitPath --> AddVersion["online_agents[agent_path].append(version)"]
    AddVersion --> SortVersions["sorted(versions, key=lambda v: [int(x) for x in v.split('.')])"]
    SortVersions --> Return["return online_agents"]
```

Sources: [scripts/list_agents.py:74-103]()

## Version Management

AIOS treats agent versions as first-class entities to ensure reproducibility and stability.

### Version Parsing

The function `parse_version_from_filename(filename)` handles the conversion from file stems to semantic strings:
*   Input: `agent_1.2.3`
*   Logic: `.replace('agent_', '')` [scripts/list_agents.py:21]()
*   Output: `1.2.3`

### Version Sorting

Versions are sorted numerically rather than lexicographically to ensure `1.10.0` is recognized as newer than `1.2.0`:
`sorted(versions, key=lambda v: [int(x) for x in v.split('.')])` [scripts/list_agents.py:68]().

## Integration with Agent Execution

Agent discovery is the prerequisite for execution. When a user submits an agent via the kernel, the system uses these discovery mechanisms to resolve the agent path.

### Process Store Integration

When an agent is discovered and executed, its lifecycle is tracked in `aios/hooks/stores/processes.py`.

```python
AGENT_PROCESSES: dict[str, Future] = {}

def addProcess(p: Future, pi: str) -> None:
    AGENT_PROCESSES[pi] = p
```

Sources: [aios/hooks/stores/processes.py:3-9]()

### CLI Usage

Users can list all available agents using the provided script:

```bash
python scripts/list_agents.py
```

This script compares `offline_agents` and `online_agents` to highlight which agents are "Ready to Use" versus "Available to Install" [scripts/list_agents.py:118-152]().

**Discovery Sequence: Code Entity Interaction**

```mermaid
sequenceDiagram
    participant CLI as "scripts/list_agents.py"
    participant AM as "AgentManager"
    participant Cache as "platformdirs (Local)"
    participant Hub as "AIOS Foundation (Online)"

    CLI->>Cache: "Scan ~/.cache/cerebrum/"
    Cache-->>CLI: "List of .agent files"
    CLI->>CLI: "parse_version_from_filename()"
    
    CLI->>AM: "list_available_agents()"
    AM->>Hub: "GET /available_agents"
    Hub-->>AM: "JSON metadata"
    AM-->>CLI: "Agent List"
    
    CLI->>CLI: "Compare Offline vs Online"
    CLI-->>User: "Display Formatted Table"
```

Sources: [scripts/list_agents.py:12-152]()

---

# Page: Agent Framework Integration

# Agent Framework Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/storage.py](aios/storage/storage.py)
- [aios/syscall/syscall.py](aios/syscall/syscall.py)
- [scripts/run_litellm.py](scripts/run_litellm.py)
- [tests/modules/agent_load/agent_load_api_test.py](tests/modules/agent_load/agent_load_api_test.py)
- [tests/modules/llm/llm_api_test.py](tests/modules/llm/llm_api_test.py)
- [tests/modules/storage/storage_api_test.py](tests/modules/storage/storage_api_test.py)

</details>



## Purpose and Scope

This document explains how agents use the **Cerebrum SDK** (the official AIOS SDK) to interact with the **AIOS Kernel**. It describes the mapping between high-level SDK APIs (`cerebrum.llm.apis`, `cerebrum.memory.apis`, `cerebrum.storage.apis`, `cerebrum.tool.apis`) and the kernel-level system calls executed by the `SyscallExecutor`.

For information about developing agents natively using the Agent Factory, see [Agent Factory](#5.1). For details on the kernel's internal scheduling, see [Scheduler](#2.3).

---

## SDK to Kernel Mapping

AIOS uses a syscall-based architecture where agents do not access resources (LLMs, Memory, Storage) directly. Instead, they use the Cerebrum SDK to submit queries which are translated into syscall objects and dispatched to the kernel.

### Natural Language Space to Code Entity Space

The following diagram bridges the conceptual "Agent Request" to the specific code entities that handle the data flow from the SDK into the Kernel's internal queues.

```mermaid
graph TD
    subgraph "Natural Language Space (Agent Logic)"
        A["Agent: 'Read my file'"] --> B["SDK Call: sto_retrieve()"]
    end

    subgraph "Cerebrum SDK Space (Code Entities)"
        B --> C["StorageQuery Object"]
        C --> D["cerebrum.storage.apis"]
    end

    subgraph "AIOS Kernel Space (Code Entities)"
        D -- "HTTP POST /query" --> E["SyscallExecutor.execute_request"]
        E --> F["SyscallExecutor.create_syscall"]
        F --> G["StorageSyscall Object"]
        G --> H["global_storage_req_queue_add_message"]
        H --> I["StorageRequestQueue"]
    end

    subgraph "Resource Manager Space"
        I --> J["StorageManager.address_request"]
        J --> K["LSFS (Local Semantic File System)"]
    end

    style G fill:#f9f9f9,stroke:#333,stroke-width:2px
    style I fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [aios/syscall/syscall.py:34-68](), [aios/syscall/syscall.py:120-121](), [aios/storage/storage.py:11-21]()

---

## Syscall Execution Lifecycle

The `SyscallExecutor` class is the central dispatcher within the kernel. It manages the lifecycle of a request from the moment it is received via the `/query` endpoint until a response is returned to the agent.

### The `SyscallExecutor` Workflow

When an agent (via the SDK) calls an API, the kernel performs the following steps:

1.  **Identification**: Assigns a unique PID and syscall ID using `id_lock` [aios/syscall/syscall.py:97-99]().
2.  **Creation**: Instantiates a specific syscall object (e.g., `LLMSyscall`, `StorageSyscall`) based on the query type [aios/syscall/syscall.py:55-67]().
3.  **Queuing**: Adds the syscall to the appropriate global request queue (e.g., `global_llm_req_queue_add_message`) [aios/syscall/syscall.py:116-129]().
4.  **Synchronization**: The executor calls `syscall.start()` and then blocks on `syscall.join()`, waiting for the scheduler to process the request and set a response [aios/syscall/syscall.py:130-131]().
5.  **Completion**: Once the syscall status is "done", the response is retrieved and returned to the SDK [aios/syscall/syscall.py:135-138]().

### Mapping Table: SDK API to Kernel Syscall

| SDK API Module | Query Class | Syscall Class | Kernel Queue |
| :--- | :--- | :--- | :--- |
| `cerebrum.llm.apis` | `LLMQuery` | `LLMSyscall` | `LLMRequestQueue` |
| `cerebrum.memory.apis` | `MemoryQuery` | `MemorySyscall` | `MemoryRequestQueue` |
| `cerebrum.storage.apis` | `StorageQuery` | `StorageSyscall` | `StorageRequestQueue` |
| `cerebrum.tool.apis` | `ToolQuery` | `ToolSyscall` | `ToolRequestQueue` |

**Sources:** [aios/syscall/syscall.py:59-67](), [aios/syscall/syscall.py:116-129](), [aios/syscall/syscall.py:27-30]()

---

## Resource Dispatching: The `address_request` Pattern

Once a syscall is pulled from the queue by the Scheduler, it is dispatched to the corresponding Manager. Managers use an `address_request` method to process the query and wrap the result in a standard response object.

### Storage Integration Example

The `StorageManager` receives a `StorageSyscall` and interacts with the underlying filesystem (typically `LSFS`).

```mermaid
sequenceDiagram
    participant S as Scheduler
    participant SM as StorageManager
    participant FS as LSFS (Filesystem)
    participant SR as StorageResponse

    S->>SM: address_request(agent_request)
    SM->>FS: address_request(agent_request)
    FS-->>SM: Raw Result (dict/list/str)
    Note over SM: Normalize result to string
    SM->>SR: StorageResponse(response_message, finished=True)
    SR-->>S: Return Response
```

**Sources:** [aios/storage/storage.py:20-41](), [tests/modules/storage/storage_api_test.py:42-52]()

### Normalization Logic
Managers are responsible for ensuring the output is compatible with the SDK's expectations. For example, the `StorageManager` converts dictionary or list results from the filesystem into JSON strings or human-readable messages like "No documents found" before returning them via `StorageResponse` [aios/storage/storage.py:22-41]().

---

## Integration Testing and Verification

The integration between the SDK APIs and the Kernel Managers is verified through comprehensive API tests. These tests simulate agent requests using dummy query objects to ensure the `address_request` logic correctly handles various operations.

### Storage API Test Case
The following pattern is used to verify that storage syscalls (like `create_file` or `write`) map correctly to the filesystem:

```python
# From tests/modules/storage/storage_api_test.py
query = DummyQuery(
    operation_type="write",
    params={"file_name": "test.txt", "content": "Hello AIOS"}
)
agent_request = DummyAgentRequest(agent_name="test_agent", query=query)
response = storage_manager.address_request(agent_request)
assert "Content has been written" in response.response_message
```

**Sources:** [tests/modules/storage/storage_api_test.py:88-93](), [tests/modules/llm/llm_api_test.py:5-6]()

---

## Benefits of SDK Integration

1.  **Framework Agnostic**: Agents from OpenAGI, AutoGen, or MetaGPT can use the same `cerebrum` APIs to access AIOS resources [README.md:363-367]().
2.  **Resource Abstraction**: Agents do not need to know if the storage is local or remote, or if the LLM is running on Ollama or OpenAI.
3.  **Metrics Collection**: The `SyscallExecutor` automatically tracks `waiting_times` and `turnaround_times` for every request made via the SDK [aios/syscall/syscall.py:143-158]().
4.  **Concurrency Control**: By using `id_lock` and thread-safe queues, AIOS ensures that multiple agents can make SDK calls simultaneously without race conditions [aios/syscall/syscall.py:97-98]().

**Sources:** [aios/syscall/syscall.py:143-158](), [README.md:50]()

---

# Page: Terminal Interface

# Terminal Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/terminal/__init__.py](aios/terminal/__init__.py)
- [aios/terminal/intent_router.py](aios/terminal/intent_router.py)
- [runtime/run_terminal.py](runtime/run_terminal.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



This page describes the AIOS Terminal: an interactive shell that accepts natural language commands and translates them into operations on the LSFS (Local Semantic File System). It covers the entry point script, the `AIOSTerminal` class, the **Intent Router** for multi-mode interaction, and the dependencies on the Cerebrum SDK.

For details on the LSFS itself (file versioning, vector indexing, Redis-backed history), see the Storage Management section [LSFS Architecture](#3.3.1). For information on how `llm_operate_file` routes through the kernel, see Agent Framework Integration [Agent Framework Integration](#5.4).

---

## Purpose and Scope

The terminal provides a human-facing interface to AIOS capabilities. Rather than issuing structured API calls, users can type natural language instructions. The terminal features a two-stage classification system (Keyword + LLM) to distinguish between general conversation and file system operations.

It is launched as a standalone script — not as part of the kernel process — and communicates with the kernel over HTTP via the Cerebrum SDK.

---

## Entry Point

The terminal is started by running:

```bash
python scripts/run_terminal.py
```

The script instantiates `AIOSTerminal` and calls `run()` [scripts/run_terminal.py:177-192]().

---

## Component Overview

**Class and file relationships**

```mermaid
flowchart TD
    script["scripts/run_terminal.py"]
    cls["AIOSTerminal"]
    router["IntentRouter\naios/terminal/intent_router.py"]
    llmapi["cerebrum.llm.apis\nllm_operate_file, llm_chat"]
    storapi["cerebrum.storage.apis\nmount"]
    kernel["AIOS Kernel\n(FastAPI process)"]
    lsfs["LSFS\naios/storage/filesystem/lsfs.py"]

    script --> cls
    cls --> router
    cls -->|"intent: chat"| llmapi
    cls -->|"intent: file_operation"| llmapi
    cls -->|"mount on startup"| storapi
    llmapi -->|"HTTP syscall"| kernel
    storapi -->|"HTTP syscall"| kernel
    kernel --> lsfs
```

Sources: [scripts/run_terminal.py:22-30](), [aios/terminal/intent_router.py:30-58]()

---

## Intent Routing

The terminal supports three modes [scripts/run_terminal.py:46-49]():
1.  **Auto**: Uses the `IntentRouter` to automatically classify input.
2.  **Chat**: Forwards all input to `llm_chat`.
3.  **File**: Forwards all input to `llm_operate_file`.

### IntentRouter Class
The `IntentRouter` [aios/terminal/intent_router.py:30-81]() uses a two-stage classification:
-   **Keyword Heuristic**: Matches input against `FILE_VERBS` (create, delete, rollback, etc.) and `FILE_NOUNS` (file, folder, path) vs `CHAT_GREETINGS` [aios/terminal/intent_router.py:39-57]().
-   **LLM Fallback**: If keywords are ambiguous, it calls `llm_chat` with a `LLM_CLASSIFY_SYSTEM_PROMPT` to determine the intent [aios/terminal/intent_router.py:179-193]().

---

## Startup Sequence

When `run()` is called, the terminal performs a mount step before entering the main command loop.

**Startup flow**

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "AIOSTerminal.run()"
    participant S as "cerebrum.storage.apis.mount"
    participant K as "AIOS Kernel"

    U->>T: "python scripts/run_terminal.py"
    T->>U: "Mount AIOS Semantic File System? [y/n]"
    U->>T: "y (optionally provide path)"
    T->>S: "mount(agent_name='terminal', root_dir=root_dir)"
    S->>K: "POST /query (StorageSyscall: mount)"
    K-->>T: "mount success"
    T->>U: "Semantic file system mounted"
```

The `mount` call [scripts/run_terminal.py:184-187]() ensures the `LSFS` [aios/storage/filesystem/lsfs.py:34-64]() is initialized for the session.

---

## Built-in Commands

| Command | Method | Behavior |
|---|---|---|
| `help` | `display_help()` | Prints a Rich table of commands [scripts/run_terminal.py:75-92]() |
| `exit` | inline | Breaks the loop and exits |
| `/chat` | `handle_slash_command()` | Force switches to Chat mode [scripts/run_terminal.py:96-99]() |
| `/file` | `handle_slash_command()` | Force switches to File mode [scripts/run_terminal.py:100-103]() |
| `/auto` | `handle_slash_command()` | Force switches to Auto routing [scripts/run_terminal.py:104-107]() |
| `list agents --online`| `handle_list_agents()` | Queries agenthub for available agents [scripts/run_terminal.py:168-172]() |

---

## Natural Language → LSFS Operation Flow

When a `file_operation` intent is detected, the terminal invokes `llm_operate_file`.

**Full dispatch path for a file command**

```mermaid
flowchart LR
    user["User: 'rollback notes.txt'"]
    router["IntentRouter\nClassify: FILE_OPERATION"]
    llm_api["llm_operate_file()\ncerebrum.llm.apis"]
    kernel["AIOS Kernel\nPOST /query"]
    lsfs["LSFS.address_request()\naios/storage/filesystem/lsfs.py"]
    redis["Redis\n(Version History)"]
    resp["Response console"]

    user --> router
    router --> llm_api
    llm_api --> kernel
    kernel --> lsfs
    lsfs --> redis
    redis --> resp
```

The `LSFS` handles operations by checking the `operation_type` in the request [aios/storage/filesystem/lsfs.py:189-191](). It uses `ChromaDB` or `QdrantDB` [aios/storage/filesystem/vector_db.py:10-184]() for semantic retrieval and `redis` [aios/storage/filesystem/lsfs.py:43-58]() for version history.

Sources: [aios/storage/filesystem/lsfs.py:189-200](), [scripts/run_terminal.py:148-155](), [aios/terminal/intent_router.py:13-28]()

---

## Prompt Format

The prompt is assembled by `get_prompt()` [scripts/run_terminal.py:53-73]() and renders as:

```text
[auto] 🚀 <username> ⟹  <basename of cwd> ≫
```

The mode indicator `[auto]`, `[chat]`, or `[file]` updates dynamically as the user switches modes or the router classifies input.

---

## Child Pages
- [Using the Terminal](#6.1) — Practical guide to the AIOSTerminal: mounting a directory, issuing natural language file commands via `llm_operate_file`, and how commands are translated to LSFS operations.

---

# Page: Using the Terminal

# Using the Terminal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/terminal/__init__.py](aios/terminal/__init__.py)
- [aios/terminal/intent_router.py](aios/terminal/intent_router.py)
- [docs/assets/terminal-figs/example.png](docs/assets/terminal-figs/example.png)
- [runtime/run_terminal.py](runtime/run_terminal.py)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



## Purpose and Scope

The AIOS Terminal is an interactive command-line interface that provides natural language access to the Logical Semantic File System (LSFS). It serves as a bridge between high-level human intent and low-level storage operations, allowing users to manage files, directories, and version history through conversational commands. The terminal features an intent-routing mechanism that distinguishes between general chat and file system operations.

For details on the underlying filesystem architecture, see [LSFS Architecture](). For LLM configuration, see [LLM Management]().

---

## Terminal Architecture

The AIOS Terminal operates as a client to the AIOS Kernel. It utilizes a two-stage intent router to determine if user input should be handled by the chat pipeline or the file operation pipeline.

### Terminal Component Stack

The following diagram maps the terminal's logical flow to the code entities across the SDK and Kernel.

```mermaid
graph TB
    User["User Input (Natural Language)"]

    subgraph "scripts/run_terminal.py"
        AIOSTerminal["AIOSTerminal Class"]
        IntentRouter["IntentRouter.classify()"]
        PromptSession["PromptSession (prompt_toolkit)"]
    end

    subgraph "cerebrum SDK (API Layer)"
        LLMOperateFile["llm_operate_file()"]
        LLMChat["llm_chat()"]
        MountAPI["mount()"]
    end

    subgraph "AIOS Kernel (Resource Managers)"
        SyscallExec["SyscallExecutor"]
        StorageMgr["StorageManager.address_request()"]
        LLMAdapter["LLMAdapter (Intent Extraction)"]
    end

    subgraph "aios/storage/filesystem/lsfs.py"
        LSFS["LSFS Class"]
        FileChangeHandler["FileChangeHandler (watchdog)"]
    end

    subgraph "Data Persistence"
        Redis["Redis (Version History)"]
        VectorDB["ChromaDB / QdrantDB"]
        LocalFS["Local Filesystem"]
    end

    User --> AIOSTerminal
    AIOSTerminal --> IntentRouter
    IntentRouter -->|"Intent.CHAT"| LLMChat
    IntentRouter -->|"Intent.FILE_OPERATION"| LLMOperateFile
    
    LLMChat --> SyscallExec
    LLMOperateFile --> SyscallExec
    MountAPI --> SyscallExec

    SyscallExec --> StorageMgr
    StorageMgr --> LSFS
    
    LSFS --> Redis
    LSFS --> VectorDB
    LSFS --> LocalFS
    LocalFS -.->|"events"| FileChangeHandler
    FileChangeHandler -.->|"updates"| Redis
```

Sources: [scripts/run_terminal.py:32-52](), [aios/terminal/intent_router.py:30-81](), [aios/storage/filesystem/lsfs.py:34-64]()

---

## Intent Routing

The terminal implements a hybrid classification strategy to handle user input. Before sending requests to the kernel, the `IntentRouter` decides the destination of the message.

### Two-Stage Classification Logic

1.  **Keyword Heuristic**: The router checks for specific verbs (e.g., "create", "delete", "rollback") and nouns (e.g., "file", "folder") [aios/terminal/intent_router.py:39-47](). It also identifies greetings and personal statements to score chat intent [aios/terminal/intent_router.py:48-57]().
2.  **LLM Fallback**: If the keyword scores are ambiguous (the ratio is below `CONFIDENCE_THRESHOLD`), the terminal calls `build_llm_classify_fn` to use an LLM for definitive classification [aios/terminal/intent_router.py:72-81](), [aios/terminal/intent_router.py:196-212]().

### Intent Mapping

| Intent | Code Symbol | Terminal Mode | SDK Function Called |
| :--- | :--- | :--- | :--- |
| Conversational | `Intent.CHAT` | `/chat` | `llm_chat()` |
| File Action | `Intent.FILE_OPERATION` | `/file` | `llm_operate_file()` |

Sources: [aios/terminal/intent_router.py:13-28](), [scripts/run_terminal.py:110-123]()

---

## Initialization and Mounting

When `scripts/run_terminal.py` is executed, the terminal requires a directory to "mount" as the root of the semantic filesystem.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant U as User
    participant T as AIOSTerminal
    participant IR as IntentRouter
    participant M as SDK mount()
    participant K as Kernel (LSFS)

    U->>T: python scripts/run_terminal.py
    T->>T: Initialize PromptSession & IntentRouter
    T->>U: Prompt for mount directory
    U->>T: Provides path (or default)
    T->>M: mount(agent_name="terminal", root_dir)
    M->>K: POST /query (StorageSyscall)
    K->>K: LSFS.sto_mount()
    K->>K: VectorDB.build_database()
    K-->>T: Mount Success
    T->>U: "Semantic file system mounted"
```

Sources: [scripts/run_terminal.py:177-195](), [aios/storage/filesystem/lsfs.py:300-310]()

The `sto_mount` operation triggers `build_database` in the vector database backend, which recursively scans the directory and indexes file contents for semantic retrieval [aios/storage/filesystem/vector_db.py:28-54]().

---

## Natural Language File Operations

The core utility of the terminal is the `llm_operate_file` pipeline. This translates a natural language string into a structured `StorageSyscall`.

### Translation to LSFS Operations

When a user provides a file command, the `AIOSTerminal` calls `llm_operate_file` [scripts/run_terminal.py:148-155](). The Kernel then parses the intent into one of the following `LSFS` operations:

| Operation Type | Implementation | Description |
| :--- | :--- | :--- |
| `create_file` | `sto_create_file` | Creates a new file at the specified path [aios/storage/filesystem/lsfs.py:268-283](). |
| `write` | `sto_write` | Writes content to a file and updates the vector index [aios/storage/filesystem/lsfs.py:312-330](). |
| `retrieve` | `sto_retrieve` | Performs semantic search using the vector DB [aios/storage/filesystem/lsfs.py:332-339](). |
| `rollback` | `sto_rollback` | Restores a previous version from Redis history [aios/storage/filesystem/lsfs.py:341-382](). |
| `share` | `sto_share` | Generates a public link via transfer.sh [aios/storage/filesystem/lsfs.py:384-438](). |

Sources: [aios/storage/filesystem/lsfs.py:189-266](), [scripts/run_terminal.py:148-155]()

---

## File Monitoring and Versioning

The Terminal leverages the LSFS `watchdog` integration to ensure that any changes made to the mounted directory (even outside the terminal) are captured.

### Versioning Data Flow

1.  **Event Detection**: `FileChangeHandler` detects `on_modified`, `on_created`, or `on_deleted` events [aios/storage/filesystem/lsfs.py:18-33]().
2.  **Locking**: The system acquires a file-specific lock from `file_locks` to prevent concurrent write corruption [aios/storage/filesystem/lsfs.py:87-89]().
3.  **Indexing**: `vector_db.update_document` is called to refresh the semantic index [aios/storage/filesystem/lsfs.py:100]().
4.  **History**: The new content is pushed to a Redis list (`lpush`) identified by the file path hash [aios/storage/filesystem/lsfs.py:113-118]().
5.  **Trimming**: The history is capped at `max_versions` (default 20) using `ltrim` [aios/storage/filesystem/lsfs.py:121-122]().

Sources: [aios/storage/filesystem/lsfs.py:85-143](), [aios/storage/filesystem/lsfs.py:35-38]()

---

## Practical Usage

### Terminal Modes
The terminal supports explicit mode switching via slash commands [scripts/run_terminal.py:93-108]():
- `/auto`: Uses `IntentRouter` to guess between chat and file ops (Default).
- `/chat`: Forces all input to the `llm_chat` pipeline.
- `/file`: Forces all input to the `llm_operate_file` pipeline.

### Command Examples

| User Input | Resulting Action |
| :--- | :--- |
| `create a directory named 'research'` | Calls `sto_create_directory` |
| `find the file about climate change` | Calls `sto_retrieve` (Semantic Search) |
| `revert report.txt to the previous version` | Calls `sto_rollback` (Redis lookup) |
| `list agents --online` | Queries the AIOS Foundation Agent Hub [scripts/run_terminal.py:168-172]() |

Sources: [scripts/run_terminal.py:75-92](), [aios/storage/filesystem/lsfs.py:189-266]()

---

# Page: Agent Hub

# Agent Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [scripts/README.md](scripts/README.md)
- [scripts/list_agents.py](scripts/list_agents.py)

</details>



This page covers the Agent Hub web frontend located in the `agenthub/` directory of the repository. Its purpose is to provide a browser-based interface to the AIOS Foundation agent marketplace, allowing users to browse, discover, and manage agents. For information about the programmatic agent discovery and management APIs used by the kernel, see **Agent Discovery and Management**. For agent execution and submission, see **Agent Execution**.

---

## Overview

The Agent Hub is a **Next.js** web application that serves as the frontend layer for the AIOS agent ecosystem. It communicates with the AIOS Foundation backend at `https://app.aios.foundation/` to list and surface available agents. The same foundation URL is used by the `AgentManager` class in the Cerebrum SDK when listing or downloading agents programmatically [scripts/list_agents.py:85-86]().

The frontend is separate from the AIOS kernel process. The kernel manages agent execution; the Agent Hub manages agent discovery and presentation [README.md:12-23]().

**Agent Hub relationship diagram:**

```mermaid
flowchart TD
    browser["Browser (User)"]
    agenthub["agenthub/ (Next.js App)"]
    foundation["app.aios.foundation (AIOS Foundation Server)"]
    agentmanager["AgentManager (cerebrum.manager.agent)"]
    kernel["AIOS Kernel (runtime/launch.py)"]
    cache["User Cache (~/.cache/cerebrum/)"]

    browser --> agenthub
    agenthub --> foundation
    agentmanager --> foundation
    agentmanager --> cache
    kernel --> agentmanager
```

Sources: [scripts/list_agents.py:85-98](), [README.md:12-23]()

---

## Technology Stack

The Agent Hub frontend uses a modern web stack designed for responsive agent visualization and marketplace interactions.

| Component | Detail |
|-----------|--------|
| Framework | Next.js |
| Language | TypeScript (`.ts`, `.tsx`) |
| SDK Integration | Cerebrum (AIOS SDK) |
| Registry | AIOS Foundation Marketplace |

The system distinguishes between the **AHM (Agent Hub Machine)**, which hosts the marketplace, and the **AUM (Agent UI Machine)**, which provides the interface for interacting with agents [README.md:63-64]().

---

## Pages and UI Components

The Agent Hub frontend is organized around two primary pages:

| Page | Purpose |
|------|---------|
| **Hero** | Landing/marketing page introducing the AIOS agent platform and its dual-component model (Kernel + SDK) [README.md:12-20](). |
| **Products** | Browsable catalog of agents available on the AIOS Foundation marketplace, categorized by author and version [scripts/list_agents.py:87-94](). |

These pages are implemented as Next.js page components within the `agenthub/` directory.

---

## Relationship to AIOS Foundation

The AIOS Foundation (`https://app.aios.foundation/`) is the central registry for agents. The Agent Hub frontend is the visual interface to this registry.

The same registry is queried programmatically via `AgentManager` in two contexts:

1. **CLI**: `aios agents list` (via `scripts/list_agents.py`) calls `AgentManager("https://app.aios.foundation/")` and invokes `list_available_agents()` to display available agents in the terminal [scripts/list_agents.py:85-86]().
2. **Agent Hub UI**: The Next.js frontend queries the same foundation server to render agent listings in the browser.

**Agent listing data flow:**

```mermaid
sequenceDiagram
    participant CLI as "aios agents list (scripts/list_agents.py)"
    participant AgentHub as "agenthub/ (Next.js)"
    participant AM as "AgentManager (cerebrum.manager.agent)"
    participant Foundation as "app.aios.foundation"
    participant Cache as "platformdirs.user_cache_dir('cerebrum')"

    CLI->>AM: "AgentManager(url).list_available_agents()"
    AM->>Foundation: "HTTP GET request"
    Foundation-->>AM: "agent list (agent_info['agent'])"
    AM-->>CLI: "online_agents dict"

    CLI->>Cache: "scan for .agent files via Path.glob()"
    Cache-->>CLI: "offline_agents versions"

    AgentHub->>Foundation: "HTTP request (direct)"
    Foundation-->>AgentHub: "agent catalog JSON"
```

Sources: [scripts/list_agents.py:23-72](), [scripts/list_agents.py:74-103]()

---

## Agent Identifier Format

Agents in the AIOS ecosystem are identified by a path-based naming convention visible in both the Agent Hub and the CLI tooling:

```
<author>/<agent-name>/<version>
```

For example, a listing from the foundation returns entries where `agent_info["agent"]` is a full path like `example/my-agent/0.0.1`. The `AgentManager` parses this by splitting on the last `/` to separate the agent path from the version [scripts/list_agents.py:88-94]().

Locally cached agents (Offline Agents) are stored under the user cache directory using `platformdirs` [scripts/list_agents.py:56]():

```
~/.cache/cerebrum/<author>/<agent-name>/agent_<version>.agent
```

The function `parse_version_from_filename` is used to extract the version string from these local `.agent` files [scripts/list_agents.py:12-21]().

---

## Separation of Concerns

The Agent Hub is purely a **discovery and presentation** layer. It does not submit or execute agents directly; that responsibility belongs to the AIOS kernel endpoints.

```mermaid
flowchart LR
    subgraph "Agent Hub (agenthub/)"
        hero["Hero Page"]
        products["Products Page"]
    end
    subgraph "AIOS Kernel (runtime/launch.py)"
        submit["/agents/submit"]
        status["/agents/{id}/status"]
    end
    subgraph "Cerebrum SDK"
        agentmanager["AgentManager"]
        cache["Local .agent cache"]
    end
    foundation["app.aios.foundation"]

    products --> foundation
    agentmanager --> foundation
    agentmanager --> cache
    submit -.-> agentmanager
```

The `AgentManager` class bridges discovery (from the foundation or local cache) and the agent factory used at execution time. The Kernel's `/agents/submit` endpoint leverages these managers to instantiate the requested agent version before scheduling it for execution [scripts/list_agents.py:1-10]().

Sources: [scripts/list_agents.py:1-10](), [README.md:63-65]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/test-ollama.yml](.github/workflows/test-ollama.yml)
- [.github/workflows/test-qdrant.yml](.github/workflows/test-qdrant.yml)
- [aios-rs/Cargo.toml](aios-rs/Cargo.toml)
- [aios/llm_core/routing.py](aios/llm_core/routing.py)

</details>



This page covers advanced configuration, optimization, and extension topics for AIOS. It includes advanced LLM routing strategies, context management for long-running generations, scheduler optimization techniques, vector database backend selection, and performance tuning guidelines.

For basic configuration, see [Configuration System](#4.1). For deployment options, see [Deployment Modes](#4.2). For testing infrastructure details, see [Testing and CI/CD](#8.1). For information about the experimental Rust rewrite, see [Rust Rewrite (aios-rs)](#8.2).

## Advanced LLM Configuration

### Smart Routing for Cost Optimization

AIOS supports two routing strategies for LLM requests: Sequential (round-robin) and Smart (cost/performance-aware). The routing strategy is selected via the `RouterStrategy` enumeration [aios/llm_core/routing.py:49-52]().

#### Routing Strategy Architecture

```mermaid
graph TB
    subgraph "Configuration"
        ConfigYAML["config.yaml<br/>router.strategy"]
        RouterEnum["RouterStrategy Enum<br/>Sequential | Smart"]
    end
    
    subgraph "LLM Adapter Initialization"
        LLMAdapter["LLMAdapter.__init__"]
        RouterFactory["Router Factory"]
    end
    
    subgraph "Sequential Routing"
        SeqRouter["SequentialRouting<br/>routing.py:53-121"]
        RoundRobin["Round-robin selection<br/>get_model_idxs"]
    end
    
    subgraph "Smart Routing"
        SmartRouter["SmartRouting<br/>routing.py:182-191"]
        QueryStore["QueryStore<br/>ChromaDB/Qdrant<br/>Historical queries"]
        CostAPI["get_cost_per_token<br/>litellm.model_cost<br/>Live pricing"]
        Optimizer["LP Optimizer<br/>pulp.LpProblem<br/>Cost minimization"]
    end
    
    ConfigYAML --> RouterEnum
    RouterEnum --> LLMAdapter
    LLMAdapter --> RouterFactory
    
    RouterFactory -->|"strategy==Sequential"| SeqRouter
    RouterFactory -->|"strategy==Smart"| SmartRouter
    
    SeqRouter --> RoundRobin
    
    SmartRouter --> QueryStore
    SmartRouter --> CostAPI
    SmartRouter --> Optimizer
    
    QueryStore -->|"Similar queries"| Optimizer
    CostAPI -->|"Input/output prices"| Optimizer
```
**Sources:** [aios/llm_core/routing.py:49-52](), [aios/llm_core/routing.py:53-121](), [aios/llm_core/routing.py:182-191]()

#### Sequential Routing
The `SequentialRouting` class implements a round-robin selection strategy. It ensures that multiple models are utilized in sequence, distributing queries evenly across available configurations [aios/llm_core/routing.py:53-79]().

#### Smart Routing
The `SmartRouting` class is a cost- and performance-aware router [aios/llm_core/routing.py:182-191](). It features:
*   **Live Pricing**: Fetches current `input_cost_per_token` and `output_cost_per_token` from `litellm.model_cost` [aios/llm_core/routing.py:123-132]().
*   **Automatic Bootstrapping**: Downloads a prepared JSONL corpus from Google Drive using `gdown` to initialize the local `QueryStore` on first run [aios/llm_core/routing.py:185-187]().
*   **Token Estimation**: Uses `litellm.token_counter` to calculate lengths for optimization constraints [aios/llm_core/routing.py:134-138]().

## Testing and CI/CD

AIOS uses GitHub Actions for continuous integration, specifically focusing on integration testing for resource managers like LLMs and Vector Databases.

For details, see [Testing and CI/CD](#8.1).

### Integration Test Patterns
The codebase utilizes specific workflows to validate external dependencies:
*   **Ollama Integration**: The `test-ollama.yml` workflow installs the Ollama binary, serves it in the background, pulls models like `qwen3:1.7b`, and launches the AIOS kernel to run unit tests against the live local LLM [ .github/workflows/test-ollama.yml:44-83]().
*   **Qdrant Integration**: The `test-qdrant.yml` workflow uses a Docker service container for `qdrant/qdrant:latest` and runs `tests.modules.test_qdrant_integration` with the `VECTOR_DB_BACKEND` set to `qdrant` [.github/workflows/test-qdrant.yml:21-57]().

```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Service as External Service (Ollama/Qdrant)
    participant Kernel as AIOS Kernel
    participant Test as unittest
    
    GHA->>Service: Start Service (Background/Docker)
    GHA->>Kernel: launch_kernel.sh
    GHA->>Test: python -m unittest
    Test->>Kernel: Syscall (POST /query)
    Kernel->>Service: Resource Request
    Service-->>Kernel: Data/Inference
    Kernel-->>Test: Syscall Response
    Test-->>GHA: Exit Code
```
**Sources:** [.github/workflows/test-ollama.yml:44-83](), [.github/workflows/test-qdrant.yml:21-57]()

## Rust Rewrite (aios-rs)

The `aios-rs` project is an experimental scaffold aiming to port the core AIOS framework to Rust for improved performance and safety [aios-rs/Cargo.toml:1-5]().

For details, see [Rust Rewrite (aios-rs)](#8.2).

### Core Architecture Traits
The rewrite defines the system through six fundamental traits that mirror the Python resource managers:
1.  `ContextManager`
2.  `LLMAdapter`
3.  `MemoryManager`
4.  `Scheduler`
5.  `StorageManager`
6.  `ToolManager`

The current implementation provides placeholder structures and basic dependency management via `anyhow` [aios-rs/Cargo.toml:10-12]().

**Sources:** [aios-rs/Cargo.toml:1-12]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cancel-workflow.yml](.github/workflows/cancel-workflow.yml)
- [.github/workflows/test-ollama.yml](.github/workflows/test-ollama.yml)
- [.github/workflows/test-qdrant.yml](.github/workflows/test-qdrant.yml)
- [aios/config/config.yaml.example](aios/config/config.yaml.example)
- [aios/llm_core/routing.py](aios/llm_core/routing.py)
- [tests/modules/llm/ollama/test_dynamic_registration_pbt.py](tests/modules/llm/ollama/test_dynamic_registration_pbt.py)
- [tests/modules/llm/ollama/test_single.py](tests/modules/llm/ollama/test_single.py)
- [tests/modules/memory/test_mem0_provider.py](tests/modules/memory/test_mem0_provider.py)
- [tests/modules/memory/test_zep_provider.py](tests/modules/memory/test_zep_provider.py)

</details>



This page documents the test suite layout, GitHub Actions workflows, integration test patterns for Ollama and Qdrant, and how to run tests locally. For information about setting up a development environment (pre-commit hooks, pyproject.toml), see [Development Environment](9.2).

## Test Suite Layout

Tests live under `tests/` and are organized by the component under test.

```
tests/
├── __init__.py
└── modules/
    ├── test_qdrant_integration.py   # Qdrant retriever + vector DB integration
    ├── memory/
    │   ├── test_mem0_provider.py    # Mem0 provider standalone tests
    │   └── test_zep_provider.py     # Zep provider standalone tests
    └── llm/
        └── ollama/
            ├── test_single.py       # LLM chat syscall tests via Ollama
            └── test_dynamic_registration_pbt.py # Property-based tests for registration
```

The Ollama CI workflow discovers tests using `find . -type f -path "*/llm/ollama/*" -name "*.py"`, so any new Ollama test files placed under `tests/modules/llm/ollama/` are automatically picked up.

Sources: [tests/__init__.py:1-1](), [tests/modules/llm/ollama/test_single.py:1-117](), [tests/modules/memory/test_mem0_provider.py:1-13](), [tests/modules/memory/test_zep_provider.py:1-15](), [.github/workflows/test-ollama.yml:70-81]()

## GitHub Actions Workflows

Three primary workflows live under `.github/workflows/`:

| File | Trigger | Purpose |
|---|---|---|
| `test-ollama.yml` | PR / push to `main` | Install Ollama, pull models, launch kernel, run LLM chat tests |
| `test-qdrant.yml` | PR / push to `main` | Start Qdrant Docker service, run retriever + vector DB tests |
| `cancel-workflow.yml` | PR closed (merged) | Cancel stale in-progress workflow runs for the merged PR |

Both test workflows use `concurrency` groups keyed on the workflow name and PR number (or ref), with `cancel-in-progress: true`, so only the latest run for a given PR is ever active.

Sources: [.github/workflows/test-ollama.yml:1-17](), [.github/workflows/test-qdrant.yml:1-16](), [.github/workflows/cancel-workflow.yml:1-22]()

## CI Workflow Details

### `test-ollama.yml` — Ollama LLM Tests

**Diagram: Ollama CI Pipeline (`test-ollama.yml`)**

```mermaid
flowchart TD
    Trigger["PR or push to main"] --> SetupPython["actions/setup-python@v5\nPython 3.10"]
    SetupPython --> InstallDeps["uv pip install -r requirements.txt"]
    InstallDeps --> ConfigSetup["cp config.yaml.example config.yaml"]
    ConfigSetup --> InstallOllama["curl ollama install.sh\nollama serve (background)"]
    InstallOllama --> PullModels["ollama pull qwen3:1.7b\nollama pull qwen3:4b"]
    PullModels --> LaunchKernel["bash runtime/launch_kernel.sh\n(background, poll /status)"]
    LaunchKernel --> DiscoverTests["find . -path */llm/ollama/* -name *.py"]
    DiscoverTests --> RunTests["python -m unittest per test file"]
    RunTests --> UploadLogs["actions/upload-artifact@v4\nollama-llm.log, kernel.log, test_results/"]
```

Key environment variables set by the workflow:

| Variable | Value | Purpose |
|---|---|---|
| `OLLAMA_MAX_WAIT` | `60` | Seconds to poll for Ollama readiness |
| `KERNEL_MAX_WAIT` | `60` | Seconds to poll for kernel readiness at `/status` |

The kernel is launched via `bash runtime/launch_kernel.sh` which runs `python -m runtime.launch`. Both Ollama and the kernel are polled with `curl` in a loop before proceeding.

Sources: [.github/workflows/test-ollama.yml:22-66](), [aios/config/config.yaml.example:34-42]()

---

### `test-qdrant.yml` — Qdrant Integration Tests

**Diagram: Qdrant CI Pipeline (`test-qdrant.yml`)**

```mermaid
flowchart TD
    Trigger["PR or push to main"] --> QdrantService["Docker service: qdrant/qdrant:latest\nport 6333:6333"]
    QdrantService --> SetupPython["actions/setup-python@v5\nPython 3.10"]
    SetupPython --> InstallDeps["uv pip install -r requirements.txt"]
    InstallDeps --> RunTests["python -m unittest\ntests.modules.test_qdrant_integration"]
```

Environment variables injected into the job:

| Variable | Value |
|---|---|
| `VECTOR_DB_BACKEND` | `qdrant` |
| `QDRANT_HOST` | `localhost` |
| `QDRANT_PORT` | `6333` |
| `QDRANT_EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` |

Sources: [.github/workflows/test-qdrant.yml:21-32]()

## Running Tests Locally

### Ollama LLM Tests

1. Install and start Ollama, pull the required models:
   ```bash
   ollama serve &
   ollama pull qwen3:1.7b
   ollama pull qwen3:4b
   ```

2. Launch the AIOS kernel in a separate terminal:
   ```bash
   bash runtime/launch_kernel.sh
   ```

3. Run a specific test file directly:
   ```bash
   python -m unittest tests.modules.llm.ollama.test_single
   ```

Sources: [.github/workflows/test-ollama.yml:44-57](), [tests/modules/llm/ollama/test_single.py:116-117]()

### Memory Provider Tests (Mem0 & Zep)

Standalone tests for pluggable memory providers bypass the scheduler and interact directly with the `MemoryManager`.

- **Mem0**: Requires `ollama pull nomic-embed-text` and `pip install mem0ai`.
- **Zep**: Requires `pip install zep-cloud` and a valid API key in `config.yaml`.

```bash
# Run Mem0 tests
python tests/modules/memory/test_mem0_provider.py

# Run Zep tests
python tests/modules/memory/test_zep_provider.py
```

Sources: [tests/modules/memory/test_mem0_provider.py:6-14](), [tests/modules/memory/test_zep_provider.py:7-14]()

## Integration Test Patterns

### Property-Based Testing (PBT)

The suite uses `hypothesis` for property-based testing of the LLM dynamic registration mechanism. This validates that the `LLMAdapter` can correctly register models discovered on an Ollama server that were not explicitly listed in `config.yaml`.

**Diagram: Dynamic Registration Logic Flow**

```mermaid
sequenceDiagram
    participant Agent
    participant LLMAdapter
    participant OllamaServer
    Agent->>LLMAdapter: execute_llm_syscalls(model="qwen3:4b")
    LLMAdapter->>LLMAdapter: _dynamic_register_ollama_model("qwen3:4b")
    LLMAdapter->>OllamaServer: GET /api/tags
    OllamaServer-->>LLMAdapter: JSON model list
    LLMAdapter->>LLMAdapter: _initialize_single_llm()
    LLMAdapter-->>Agent: Syscall Success
```

Sources: [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:1-14](), [tests/modules/llm/ollama/test_dynamic_registration_pbt.py:100-134]()

### LLM API Testing

The `TestLLMAPI` class validates that the kernel correctly handles chat requests. It uses a `TestAgent` wrapper to simulate SDK calls.

**Diagram: Natural Language Space to Code Entity Space (LLM API)**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        Query["'What is 25 times 4?'"]
    end
    subgraph "Code Entity Space"
        SDK["cerebrum.llm.apis.llm_chat"]
        Kernel["runtime.launch (FastAPI)"]
        Adapter["aios.llm_core.adapter.LLMAdapter"]
        Ollama["OllamaBackend"]
    end
    Query --> SDK
    SDK -- "POST /query" --> Kernel
    Kernel --> Adapter
    Adapter --> Ollama
```

Sources: [tests/modules/llm/ollama/test_single.py:15-29](), [aios/llm_core/routing.py:87-121]()

### Memory Manager Testing

Memory provider tests validate the `address_request` dispatch pattern. They verify CRUD operations (add, get, retrieve, update) against the `MemoryManager`.

**Diagram: Memory Request Dispatch**

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        MemInput["'The Eiffel Tower is in Paris'"]
    end
    subgraph "Code Entity Space"
        Syscall["aios.syscall.memory.MemorySyscall"]
        Manager["aios.memory.manager.MemoryManager"]
        Provider["aios.memory.providers.Mem0Provider"]
        Note["aios.memory.note.MemoryNote"]
    end
    MemInput --> Syscall
    Syscall --> Manager
    Manager -- "address_request()" --> Provider
    Provider --> Note
```

Sources: [tests/modules/memory/test_mem0_provider.py:89-100](), [tests/modules/memory/test_zep_provider.py:83-93](), [aios/config/config.yaml.example:64-75]()

## Troubleshooting

### LLM Backend Issues
- **Ollama Timeout**: Increase `OLLAMA_MAX_WAIT` in CI if the server takes too long to initialize.
- **Model Missing**: Ensure `ollama pull` was successful for the specific model version (e.g., `qwen3:1.7b`).

### Memory Provider Issues
- **Mem0 Import**: Ensure `mem0ai` is installed, not the stub `mem0` package.
- **Zep Session**: Zep Cloud requires a user/session to exist before adding messages; the provider handles this automatically but standalone tests may need explicit setup.

Sources: [.github/workflows/test-ollama.yml:22-25](), [tests/modules/memory/test_mem0_provider.py:46-52](), [tests/modules/memory/test_zep_provider.py:96-108]()

---

# Page: Rust Rewrite (aios-rs)

# Rust Rewrite (aios-rs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aios-rs/Cargo.toml](aios-rs/Cargo.toml)
- [aios-rs/README.md](aios-rs/README.md)
- [aios-rs/src/lib.rs](aios-rs/src/lib.rs)
- [aios-rs/src/llm.rs](aios-rs/src/llm.rs)
- [aios-rs/src/memory.rs](aios-rs/src/memory.rs)
- [aios-rs/src/scheduler.rs](aios-rs/src/scheduler.rs)
- [aios-rs/src/storage.rs](aios-rs/src/storage.rs)
- [aios-rs/src/tool.rs](aios-rs/src/tool.rs)

</details>



## Purpose and Scope

This page documents the experimental Rust rewrite of the AIOS framework, located in the `aios-rs/` directory. The `aios-rs` crate is an early-stage foundation that defines core trait abstractions mirroring the Python AIOS architecture, with minimal reference implementations. It is designed to enable incremental porting and hybrid operation between Rust and Python components.

This is **not** a complete reimplementation. The current status is a scaffold with trait definitions and placeholder implementations. For information about the production Python-based AIOS kernel, see [AIOS Kernel](#2). For deployment and configuration of the Python system, see [Configuration and Deployment](#4).

---

## Overview

The Rust rewrite (`aios-rs`) provides a foundation for gradually migrating performance-critical or concurrency-sensitive components of AIOS from Python to Rust. The design philosophy is to:

1. Define clear trait boundaries matching the Python architecture [aios-rs/src/lib.rs:3-6]().
2. Provide minimal working implementations for each subsystem [aios-rs/src/lib.rs:10]().
3. Enable mixed-language operation via FFI or IPC bridges (planned) [aios-rs/src/lib.rs:11-12]().
4. Optimize concurrency and memory management using Rust's ownership model [aios-rs/src/lib.rs:13]().

The crate is currently at version `0.1.0` [aios-rs/Cargo.toml:3]() and scaffold version `0.0.1-alpha` as defined in [aios-rs/src/lib.rs:35]().

**Sources:** [aios-rs/src/lib.rs:1-46](), [aios-rs/README.md:1-55](), [aios-rs/Cargo.toml:1-11]()

---

## Architecture

The `aios-rs` crate mirrors the Python AIOS architecture by defining six core subsystems as Rust traits. Each trait has a minimal reference implementation for testing and development.

### Module Structure

```mermaid
graph TB
    subgraph "aios-rs Crate Structure"
        LibRoot["lib.rs<br/>Crate Root"]
        Prelude["prelude.rs<br/>Convenience Exports"]
        
        subgraph "Core Trait Modules"
            ContextMod["context.rs<br/>ContextManager trait"]
            MemoryMod["memory.rs<br/>MemoryManager trait"]
            SchedulerMod["scheduler.rs<br/>Scheduler trait"]
            StorageMod["storage.rs<br/>StorageManager trait"]
            ToolMod["tool.rs<br/>ToolManager trait"]
            LLMMod["llm.rs<br/>LLMAdapter trait"]
        end
        
        subgraph "Reference Implementations"
            InMemMem["InMemoryMemoryManager"]
            NoopSched["NoopScheduler"]
            FsStore["FsStorageManager"]
            NoopTool["NoopToolManager"]
            EchoLLM["EchoLLM"]
        end
    end
    
    LibRoot --> ContextMod
    LibRoot --> MemoryMod
    LibRoot --> SchedulerMod
    LibRoot --> StorageMod
    LibRoot --> ToolMod
    LibRoot --> LLMMod
    
    Prelude --> ContextMod
    Prelude --> MemoryMod
    Prelude --> SchedulerMod
    Prelude --> StorageMod
    Prelude --> ToolMod
    LibRoot --> Prelude
    
    MemoryMod --> InMemMem
    SchedulerMod --> NoopSched
    StorageMod --> FsStore
    ToolMod --> NoopTool
    LLMMod --> EchoLLM
```

**Sources:** [aios-rs/src/lib.rs:18-33](), [aios-rs/src/prelude.rs:1-8]()

### Trait Mapping to Python Architecture

The following diagram maps Rust traits to their Python equivalents in the AIOS kernel:

```mermaid
graph LR
    subgraph "Python AIOS (aios/)"
        PyMemory["MemoryManager<br/>memory_manager.py"]
        PySched["BaseScheduler<br/>scheduler.py"]
        PyStorage["StorageManager<br/>storage_manager.py"]
        PyTool["ToolManager<br/>tool_manager.py"]
        PyLLM["LLMAdapter<br/>llm_kernel.py"]
    end
    
    subgraph "Rust aios-rs (aios-rs/src/)"
        RustMemory["MemoryManager trait<br/>memory.rs"]
        RustSched["Scheduler trait<br/>scheduler.rs"]
        RustStorage["StorageManager trait<br/>storage.rs"]
        RustTool["ToolManager trait<br/>tool.rs"]
        RustLLM["LLMAdapter trait<br/>llm.rs"]
    end
    
    PyMemory -.->|"mirrors"| RustMemory
    PySched -.->|"mirrors"| RustSched
    PyStorage -.->|"mirrors"| RustStorage
    PyTool -.->|"mirrors"| RustTool
    PyLLM -.->|"mirrors"| RustLLM
```

**Sources:** [aios-rs/src/lib.rs:1-16](), [aios-rs/README.md:6-10]()

---

## Core Modules

### Memory Manager (`memory.rs`)

The `MemoryManager` trait defines CRUD operations for agent memory notes, mirroring the Python `BaseMemoryManager`.

**Data Structures:**

```mermaid
classDiagram
    class MemoryNote {
        +String id
        +String content
        +Vec~String~ keywords
        +Vec~String~ tags
        +Option~String~ category
        +u64 timestamp
        +new(id, content) MemoryNote
    }
    
    class MemoryQuery {
        +String operation
        +HashMap~String,String~ params
    }
    
    class MemoryResponse {
        +bool success
        +Option~String~ memory_id
        +Option~String~ content
        +Option~String~ error
        +ok_id(id) MemoryResponse
        +ok_content(content) MemoryResponse
        +err(msg) MemoryResponse
    }
    
    class MemoryManager {
        <<trait>>
        +add_memory(note) MemoryResponse
        +remove_memory(id) MemoryResponse
        +update_memory(note) MemoryResponse
        +get_memory(id) MemoryResponse
    }
    
    class InMemoryMemoryManager {
        -HashMap~String,MemoryNote~ notes
        +new() Self
    }
    
    MemoryManager <|.. InMemoryMemoryManager
    MemoryManager --> MemoryNote
    MemoryManager --> MemoryResponse
```

**Trait Definition:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `add_memory` | `fn add_memory(&mut self, note: MemoryNote) -> MemoryResponse` | Store new memory note [aios-rs/src/memory.rs:52]() |
| `remove_memory` | `fn remove_memory(&mut self, id: &str) -> MemoryResponse` | Delete memory by ID [aios-rs/src/memory.rs:53]() |
| `update_memory` | `fn update_memory(&mut self, note: MemoryNote) -> MemoryResponse` | Modify existing memory [aios-rs/src/memory.rs:54]() |
| `get_memory` | `fn get_memory(&self, id: &str) -> MemoryResponse` | Retrieve memory content [aios-rs/src/memory.rs:55]() |

**Reference Implementation:**

`InMemoryMemoryManager` [aios-rs/src/memory.rs:58-83]() uses a `HashMap<String, MemoryNote>` for in-memory storage. No vector database integration is implemented yet.

**Sources:** [aios-rs/src/memory.rs:1-84]()

---

### Storage Manager (`storage.rs`)

The `StorageManager` trait provides key-value storage operations, intended to eventually support LSFS (Logical Semantic File System) capabilities.

**Trait Definition:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `put` | `fn put(&self, key: &str, data: &[u8]) -> anyhow::Result<()>` | Store binary data [aios-rs/src/storage.rs:5]() |
| `get` | `fn get(&self, key: &str) -> anyhow::Result<Option<Vec<u8>>>` | Retrieve data by key [aios-rs/src/storage.rs:6]() |

**Reference Implementation:**

`FsStorageManager` [aios-rs/src/storage.rs:9-23]() implements file-system-backed storage. Keys are treated as relative paths under a configured root directory, with automatic parent directory creation on `put` [aios-rs/src/storage.rs:15](). `get` returns `None` when the key does not exist [aios-rs/src/storage.rs:21]().

**Limitations:** No versioning, semantic search, or Redis integration yet. See [LSFS Architecture](#3.3.1) for the Python implementation.

**Sources:** [aios-rs/src/storage.rs:1-24]()

---

### Tool Manager (`tool.rs`)

The `ToolManager` trait is a placeholder for tool execution capabilities.

**Trait Definition:**

`ToolManager` [aios-rs/src/tool.rs:4-6]() declares an `invoke` method accepting a tool name and input string, returning a `Result<String>`. The trait requires `Send + Sync`.

**Reference Implementation:**

`NoopToolManager` [aios-rs/src/tool.rs:8-13]() simply echoes the tool name and input. Tool execution functionality is not yet ported.

**Sources:** [aios-rs/src/tool.rs:1-14]()

---

### LLM Adapter (`llm.rs`)

The `LLMAdapter` trait defines the interface for LLM inference requests, designed to eventually support multiple backends similar to the Python `LLMAdapter`.

**Trait Definition:**

`LLMAdapter` [aios-rs/src/llm.rs:4-6]() declares a single synchronous `infer` method accepting an `LLMRequest` and returning `Result<LLMResponse>`. The trait requires `Send + Sync`.

**Data Structures:**

| Struct | Fields | Purpose |
|--------|--------|---------|
| `LLMRequest` | `prompt: String` | Input to LLM [aios-rs/src/llm.rs:9]() |
| `LLMResponse` | `content: String` | LLM output [aios-rs/src/llm.rs:11]() |

**Reference Implementation:**

`EchoLLM` [aios-rs/src/llm.rs:13-18]() echoes the input prompt prefixed with "echo: ".

**Sources:** [aios-rs/src/llm.rs:1-19]()

---

### Scheduler (`scheduler.rs`)

The `Scheduler` trait defines the lifecycle interface for request schedulers.

**Trait Definition:**

`Scheduler` [aios-rs/src/scheduler.rs:5-8]() declares `start` and `stop` lifecycle methods, returning `anyhow::Result<()>`. The trait requires `Send + Sync`.

**Reference Implementation:**

`NoopScheduler` [aios-rs/src/scheduler.rs:10-30]() holds references to all resource managers but performs no actual scheduling. It demonstrates the dependency injection pattern:

```mermaid
graph TB
    NoopScheduler["NoopScheduler"]
    LLMRef["Arc&lt;dyn LLMAdapter&gt;"]
    MemRef["Arc&lt;Mutex&lt;dyn MemoryManager&gt;&gt;"]
    StorageRef["Arc&lt;dyn StorageManager&gt;"]
    ToolRef["Arc&lt;dyn ToolManager&gt;"]
    
    NoopScheduler --> LLMRef
    NoopScheduler --> MemRef
    NoopScheduler --> StorageRef
    NoopScheduler --> ToolRef
```

**Sources:** [aios-rs/src/scheduler.rs:1-31]()

---

### Context Manager (`context.rs`)

The `ContextManager` trait is defined as an empty placeholder trait in this version of the scaffold.

**Trait Definition:**

`ContextManager` [aios-rs/src/context.rs:4]() is declared as a `Send + Sync` trait with no required methods in the current implementation.

**Sources:** [aios-rs/src/context.rs:1-4]()

---

## Wiring Components Together

The following diagram shows how reference implementations are instantiated and wired:

```mermaid
graph TB
    subgraph "Component Initialization"
        CreateLLM["Arc::new(EchoLLM)"]
        CreateMem["Arc::new(Mutex::new(<br/>InMemoryMemoryManager::new()))"]
        CreateStore["Arc::new(FsStorageManager::new(<br/>/tmp/aios_store))"]
        CreateTool["Arc::new(NoopToolManager)"]
    end
    
    subgraph "Scheduler Assembly"
        NoopNew["NoopScheduler::new(<br/>llm, memory, storage, tool)"]
    end
    
    subgraph "Lifecycle"
        Start["scheduler.start()"]
        Stop["scheduler.stop()"]
    end
    
    CreateLLM --> NoopNew
    CreateMem --> NoopNew
    CreateStore --> NoopNew
    CreateTool --> NoopNew
    
    NoopNew --> Start
    Start --> Stop
```

A complete wiring example is shown in [aios-rs/README.md:34-48](). The pattern is: construct each resource manager, wrap in `Arc` (or `Arc<Mutex<_>>` for `MemoryManager`), pass all four into `NoopScheduler::new`, then call `start` and `stop`.

**Sources:** [aios-rs/README.md:34-48](), [aios-rs/src/scheduler.rs:18-25]()

---

## Current Status and Limitations

The `aios-rs` scaffold has the following limitations:

| Feature | Status | Notes |
|---------|--------|-------|
| **Async Runtime** | ❌ Not implemented | Tokio not added; all operations are synchronous [aios-rs/README.md:8]() |
| **Vector Database** | ❌ Not implemented | No Chroma, Qdrant, or embedding integration [aios-rs/README.md:9]() |
| **FFI/IPC Bridge** | ❌ Not implemented | No pyo3 or JSON-RPC bridge to Python [aios-rs/README.md:10]() |
| **Streaming LLM** | ❌ Not implemented | `LLMAdapter::infer` returns complete responses only [aios-rs/src/llm.rs:5]() |
| **Scheduling Logic** | ❌ Not implemented | `NoopScheduler` has no queue processing [aios-rs/src/scheduler.rs:27-30]() |
| **Trait Definitions** | ✅ Complete | All six core traits defined with Send + Sync bounds [aios-rs/README.md:6]() |

**Sources:** [aios-rs/README.md:5-10](), [aios-rs/src/lib.rs:1-46]()

---

## Roadmap

The incremental development roadmap is documented in [aios-rs/README.md:12-19]() and [aios-rs/src/lib.rs:8-15]():

1. **Flesh out trait contracts:** Add streaming, structured errors, and async support [aios-rs/README.md:13]().
2. **Concrete async implementations:** Integrate Tokio and channels [aios-rs/README.md:14]().
3. **Vector store abstraction:** Add pluggable backends for vector DBs [aios-rs/README.md:15]().
4. **Python Bridge:** Introduce `pyo3` or JSON-RPC for hybrid operation [aios-rs/README.md:16]().
5. **Port scheduling strategies:** Implement FIFO and Round Robin with test parity [aios-rs/README.md:17]().
6. **Feature Flags:** Add `vector`, `python-bridge`, and `tokio-scheduler` flags [aios-rs/README.md:18]().

**Sources:** [aios-rs/README.md:12-20](), [aios-rs/src/lib.rs:8-15]()

---

## Quick Start

### Building and Testing

Run `cargo test` from the `aios-rs/` directory [aios-rs/README.md:25](). The test suite currently includes a version constant check [aios-rs/src/lib.rs:37-45]().

### Using as a Path Dependency

While developing locally, reference the crate as a path dependency in your `Cargo.toml`:
```toml
[dependencies]
aios-rs = { path = "../aios-rs" }
```
[aios-rs/README.md:28-32]()

**Sources:** [aios-rs/README.md:21-48](), [aios-rs/src/prelude.rs:1-8]()

---

# Page: Developer Guides

# Developer Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/001-bug-report.yml](.github/ISSUE_TEMPLATE/001-bug-report.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aios/__init__.py](aios/__init__.py)
- [aios/context/__init__.py](aios/context/__init__.py)
- [aios/context/base.py](aios/context/base.py)

</details>



This section covers everything needed to contribute to the AIOS codebase: the pull request workflow, code quality standards, and local development environment setup.

- **[Contributing Guidelines](#9.1)** — PR title conventions, documentation requirements, and the review process
- **[Development Environment](#9.2)** — pre-commit hooks, Ruff linter setup, `pyproject.toml`, and the pytest configuration

For deployment configuration see [Configuration and Deployment](#4). For building agents that run on AIOS see [Agent Development](#5).

## Contribution Workflow

The AIOS project follows a standard fork-and-pull-request workflow. All contributions go through a review process before being merged into the main codebase.

```mermaid
graph TD
    Fork["Fork agiresearch/AIOS<br/>to your-username/AIOS"]
    Clone["Clone your fork<br/>git clone"]
    Branch["Create feature branch<br/>git checkout -b feat/your-feature"]
    Code["Write code + tests"]
    PreCommit["Pre-commit hooks run<br/>Ruff linter<br/>Trailing whitespace check<br/>YAML validation"]
    Commit["git commit -m 'feat: description'"]
    Push["git push origin feat/your-feature"]
    PR["Open Pull Request<br/>Fill PR template"]
    Review["Code Review Process<br/>Assigned to reviewer"]
    Updates["Address review comments<br/>Push additional commits"]
    Merge["PR merged to main"]
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> PreCommit
    PreCommit -->|Pass| Commit
    PreCommit -->|Fail| Code
    Commit --> Push
    Push --> PR
    PR --> Review
    Review -->|Changes requested| Updates
    Updates --> Review
    Review -->|Approved| Merge
```

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

## Pull Request Requirements

All pull requests must meet specific requirements to be reviewed and merged. The PR template enforces these standards.

### PR Title Format

PR titles must follow a specific prefix convention to indicate the type of change. The format is `prefix: description`.

| Prefix | Purpose | Example |
|--------|---------|---------|
| `feat` | Add new features | `feat: add Anthropic backend support` |
| `fix` | Fix bugs | `fix: resolve memory leak in scheduler` |
| `docs` | Modify documents | `docs: update LLM backend configuration guide` |
| `style` | Format changes without logic changes | `style: apply black formatting to storage module` |
| `refactor` | Restructure code without new features | `refactor: extract syscall validation logic` |
| `perf` | Performance improvements | `perf: optimize batch processing in FIFO scheduler` |
| `test` | Add or modify tests | `test: add integration tests for Qdrant backend` |
| `chore` | Build changes or dependencies | `chore: update litellm to v1.50.0` |
| `revert` | Revert previous changes | `revert: rollback scheduler time-slice change` |

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:7-17]()

### Documentation Updates

When adding new features or updating existing functions, documentation must be reviewed and updated. The source code for documentation is located in the `docs` directory.

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:4-5]()

### Review Process

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub
    participant Reviewer
    participant CI
    
    Contributor->>GitHub: Submit PR with proper title format
    GitHub->>CI: Trigger automated checks
    CI->>CI: Run pre-commit hooks
    CI->>CI: Run test suite
    CI-->>GitHub: Report status
    
    alt CI checks pass
        GitHub->>Reviewer: Auto-assign based on expertise
        Reviewer->>Reviewer: Review code quality
        Reviewer->>Reviewer: Check documentation
        Reviewer->>Reviewer: Verify tests
        
        alt Changes needed
            Reviewer->>Contributor: Request changes
            Contributor->>GitHub: Push updates
            GitHub->>CI: Re-run checks
        else Approved
            Reviewer->>GitHub: Approve PR
            Reviewer->>GitHub: Merge to main
        end
    else CI checks fail
        GitHub->>Contributor: Request fixes
        Contributor->>GitHub: Fix and push
    end
```

If no one reviews your PR within a few days, mention one of the core maintainers: `dongyuanjushi`, `evison`, `BRama10`, `JHSUYU`, `WujiangXu`, `MingyuJ666`, or `xizhu1022`.

**Sources**: [.github/PULL_REQUEST_TEMPLATE.md:19-21]()

## Development Environment Setup

See [Development Environment](#9.2) for the full setup guide, which covers:

- Installing and configuring `pre-commit` hooks: `trailing-whitespace`, `end-of-file-fixer`, `check-yaml`, and `ruff`.
- `pyproject.toml` and `requirements-dev.txt` structure.
- Running the `pytest` suite locally.

### Extending Base Classes

AIOS components follow a consistent base-class pattern. When adding new functionality, you will often subclass existing base managers.

| Component Type | Base Class | Location |
|---|---|---|
| Context Manager | `BaseContextManager` | [aios/context/base.py:6-22]() |

**Sources**: [aios/context/base.py:6-22]()

## Code Quality and Linting

The project uses `ruff` for linting and `pre-commit` to ensure code quality before commits are finalized.

```mermaid
graph LR
    subgraph "Pre-commit Hooks (.pre-commit-config.yaml)"
        WS["trailing-whitespace"]
        EOF["end-of-file-fixer"]
        YAML["check-yaml"]
        Large["check-added-large-files"]
        Ruff["ruff-pre-commit"]
    end
    
    Code["Developer Code"] --> WS
    WS --> EOF
    EOF --> YAML
    YAML --> Large
    Large --> Ruff
    Ruff --> Result["Commit Success/Fail"]
```

**Sources**: [.pre-commit-config.yaml:1-16]()

## Troubleshooting and Bug Reports

If you encounter issues during development, search existing issues before opening a new one. Bug reports should include:
- A descriptive title.
- Environment information (OS, GPU, CUDA version).
- A clear description and minimal reproduction example.

**Sources**: [.github/ISSUE_TEMPLATE/001-bug-report.yml:1-32]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/001-bug-report.yml](.github/ISSUE_TEMPLATE/001-bug-report.yml)
- [.github/ISSUE_TEMPLATE/002-usage.yml](.github/ISSUE_TEMPLATE/002-usage.yml)
- [.github/ISSUE_TEMPLATE/003-feature-request.yml](.github/ISSUE_TEMPLATE/003-feature-request.yml)
- [.github/ISSUE_TEMPLATE/004-new-llm-endpoint.yml](.github/ISSUE_TEMPLATE/004-new-llm-endpoint.yml)
- [.github/ISSUE_TEMPLATE/005-misc-discussion.yml](.github/ISSUE_TEMPLATE/005-misc-discussion.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)

</details>



This page documents the contribution workflow for the AIOS repository, specifically the pull request (PR) submission process, required naming conventions, documentation obligations, issue reporting, and review assignment.

---

## Issue Reporting

Before submitting a PR, contributors often identify bugs or request features via GitHub Issues. The repository provides specific templates for different types of feedback to ensure maintainers have the necessary context.

| Issue Type | Template File | Required Information |
|---|---|---|
| **Bug Report** | `001-bug-report.yml` | Environment (OS, GPU, CUDA), description, and minimal reproduction example. |
| **Usage Question** | `002-usage.yml` | Environment and a detailed description of the intended use case. |
| **Feature Request** | `003-feature-request.yml` | Motivation, pitch, and considered alternatives. |
| **New LLM Endpoint** | `004-new-llm-endpoint.yml` | Endpoint URL and expected advantages (e.g., latency, cost). |
| **Misc Discussion** | `005-misc-discussion.yml` | General discussions regarding AIOS. |

Sources: [.github/ISSUE_TEMPLATE/001-bug-report.yml:1-32](), [.github/ISSUE_TEMPLATE/002-usage.yml:1-31](), [.github/ISSUE_TEMPLATE/003-feature-request.yml:1-32](), [.github/ISSUE_TEMPLATE/004-new-llm-endpoint.yml:1-29](), [.github/ISSUE_TEMPLATE/005-misc-discussion.yml:1-13]()

---

## Pull Request Workflow

All contributions to AIOS are submitted through GitHub pull requests. The repository provides a PR template at [.github/PULL_REQUEST_TEMPLATE.md:1-22]() that defines the required structure for every submission. Contributors are expected to replace the template text with their own content before submitting.

**PR Lifecycle Diagram**

```mermaid
flowchart TD
    A["Fork or branch from main"] --> B["Make changes"]
    B --> C["Update documentation\n(if applicable)"]
    C --> D["Write PR title with\nrequired prefix"]
    D --> E["Submit PR"]
    E --> F["Reviewer assigned\nbased on expertise\nand availability"]
    F --> G{"Review outcome"}
    G -->|"Changes requested"| B
    G -->|"Approved"| H["Merged into main"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

---

## PR Title Prefixes

Every PR title must follow the format `prefix: description`. PRs that do not use a recognized prefix will not be reviewed.

| Prefix | Purpose |
|---|---|
| `feat` | Add new features |
| `fix` | Fix bugs |
| `docs` | Modify documents (README, CONTRIBUTE, etc.) |
| `style` | Modify code formatting (whitespace, commas) without changing logic |
| `refactor` | Restructure code without adding features or fixing bugs |
| `perf` | Improve performance or user experience |
| `test` | Add or update unit tests or integration tests |
| `chore` | Change build procedures or add dependencies |
| `revert` | Revert to a previous version |

**Examples of valid PR titles:**

```
feat: add Qdrant retriever support for memory manager
fix: resolve null pointer in LLMAdapter dispatch
docs: update LSFS operation reference for sto_rollback
test: add integration tests for Ollama backend
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:7-17]()

---

## Documentation Requirements

When a PR introduces new features or modifies existing behavior, the contributor must review whether documentation needs updating. If changes are needed:

- Documentation source code lives in the `docs/` directory of the repository.
- Writing instructions are available in `docs/README.md`.

This requirement applies regardless of the PR prefix used. A `feat` or `refactor` PR that alters a public API or configuration structure should include corresponding `docs/` updates in the same PR.

Sources: [.github/PULL_REQUEST_TEMPLATE.md:4-5]()

---

## Review Assignment

After submission, PRs are assigned to a reviewer based on expertise and availability. If no review occurs within a few days, contributors should `@`-mention one of the following maintainers directly on the PR:

| GitHub Handle | Profile |
|---|---|
| `dongyuanjushi` | `@dongyuanjushi` |
| `evison` | `@evison` |
| `BRama10` | `@BRama10` |
| `JHSUYU` | `@JHSUYU` |
| `WujiangXu` | `@WujiangXu` |
| `MingyuJ666` | `@MingyuJ666` |
| `xizhu1022` | `@xizhu1022` |

Sources: [.github/PULL_REQUEST_TEMPLATE.md:19-21]()

---

## PR Checklist Summary

The following diagram maps the three obligations from the PR template to their corresponding actions.

```mermaid
flowchart LR
    subgraph "PR Template Requirements"
        R1["Documentation\nUpdate"]
        R2["Title Prefix\nConvention"]
        R3["Reviewer\nPing (if stale)"]
    end

    subgraph "Actions"
        A1["Edit files under docs/\nper docs/README.md"]
        A2["Prefix: feat fix docs style\nrefactor perf test chore revert"]
        A3["@-mention maintainer\non GitHub PR thread"]
    end

    R1 --> A1
    R2 --> A2
    R3 --> A3
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-22]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [aios/__init__.py](aios/__init__.py)
- [aios/context/__init__.py](aios/context/__init__.py)
- [aios/context/base.py](aios/context/base.py)
- [aios/utils/calculator.py](aios/utils/calculator.py)
- [aios/utils/logger.py](aios/utils/logger.py)

</details>



This page covers the tooling and configuration required to set up a local development environment for contributing to AIOS. It describes the code quality pipeline (pre-commit hooks, linting), dependency management, environment variable conventions, and the test framework configuration. For information on contributing PRs and commit conventions, see [9.1 Contributing Guidelines](). For the installation and runtime setup of the AIOS kernel itself, see [4.3 Installation and Setup]().

---

## Overview

A typical AIOS development environment involves the following layers:

**Development Environment Layers**

```mermaid
flowchart TD
    A["Shell / Terminal"] --> B["Virtual Environment\n(.venv / conda)"]
    B --> C["Runtime Dependencies\n(requirements.txt)"]
    B --> D["Dev Dependencies\n(requirements-dev.txt)"]
    D --> E["pre-commit\n(.pre-commit-config.yaml)"]
    D --> F["pytest\n(tests/)"]
    E --> G["trailing-whitespace hook"]
    E --> H["end-of-file-fixer hook"]
    E --> I["check-yaml hook"]
    E --> J["ruff linter hook"]
    F --> K["tests/__init__.py\n(package root)"]
```

Sources: [.pre-commit-config.yaml:1-16](), [tests/__init__.py:1-1]()

---

## Environment Variables

Before running any component of AIOS (kernel or agents), the required API keys must be available. The AIOS kernel reads these at startup via the `ConfigManager`.

**Setup steps:**

1. Copy `.env.example` to `.env` in the repository root.
2. Fill in the keys relevant to the backends you intend to use (e.g., `OPENAI_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `GROQ_API_KEY`).
3. The AIOS CLI command `aios env set` can also write these values; see [4.4 CLI Commands]().

The kernel utilizes these environment variables to authenticate with various LLM providers and storage/memory backends.

---

## Pre-commit Hooks

AIOS uses [pre-commit](https://pre-commit.com) to enforce code quality automatically on every commit. The configuration lives in [.pre-commit-config.yaml:1-16]().

### Hook Summary

```mermaid
flowchart LR
    commit["git commit"] --> precommit["pre-commit runner"]
    precommit --> hw["trailing-whitespace\n(pre-commit-hooks v3.2.0)"]
    precommit --> eof["end-of-file-fixer\n(pre-commit-hooks v3.2.0)"]
    precommit --> cy["check-yaml\n(pre-commit-hooks v3.2.0)"]
    precommit --> clf["check-added-large-files\n(pre-commit-hooks v3.2.0)"]
    precommit --> ruff["ruff linter\n(ruff-pre-commit v0.5.0)"]
    hw --> pass_or_fail["Pass / Fail"]
    eof --> pass_or_fail
    cy --> pass_or_fail
    clf --> pass_or_fail
    ruff --> pass_or_fail
```

Sources: [.pre-commit-config.yaml:1-16]()

### Hook Details

| Hook ID | Source Repo | Version | What It Checks |
|---|---|---|---|
| `trailing-whitespace` | `pre-commit/pre-commit-hooks` | v3.2.0 | Removes trailing whitespace on every line |
| `end-of-file-fixer` | `pre-commit/pre-commit-hooks` | v3.2.0 | Ensures every file ends with a single newline |
| `check-yaml` | `pre-commit/pre-commit-hooks` | v3.2.0 | Validates YAML file syntax |
| `check-added-large-files` | `pre-commit/pre-commit-hooks` | v3.2.0 | Blocks accidental large file commits |
| `ruff` | `astral-sh/ruff-pre-commit` | v0.5.0 | Python linting (runs ruff check) |

The two hook sources are declared at [.pre-commit-config.yaml:2-3]() and [.pre-commit-config.yaml:10-11]() respectively.

### Installation

```bash
# Install pre-commit into the git hooks directory
pre-commit install

# Run all hooks against all files (one-time check)
pre-commit run --all-files
```

After `pre-commit install`, the hooks run automatically on every `git commit`. Commits will be blocked if any hook reports a failure.

Sources: [.pre-commit-config.yaml:1-16]()

---

## Python Project Configuration (`pyproject.toml`)

The `pyproject.toml` file at the repository root is the authoritative source for:

- **Build backend** declaration.
- **Ruff** linter configuration — rules enabled, line length, and ignored paths. The `ruff` pre-commit hook at [.pre-commit-config.yaml:15-16]() picks up this configuration automatically.
- **Pytest** configuration (test paths, markers, etc.) under the `[tool.pytest.ini_options]` table.

Refer to `pyproject.toml` directly for the current rule set and pytest settings.

---

## Development Dependencies (`requirements-dev.txt`)

The `requirements-dev.txt` file lists packages needed only during development and testing, separated from the runtime dependencies in `requirements.txt`. Typical entries include `pre-commit`, `pytest`, `pytest-asyncio`, and similar tooling.

Install dev dependencies into your virtual environment with:

```bash
pip install -r requirements-dev.txt
```

---

## Test Suite

### Layout

The `tests/` directory is a Python package (signalled by [tests/__init__.py:1-1]()). Test modules within it follow the standard `test_*.py` naming convention recognised by pytest.

**Test package relationships**

```mermaid
flowchart TD
    root["repository root"] --> pyproject["pyproject.toml\n(pytest config)"]
    root --> tests["tests/\n(package)"]
    tests --> init["tests/__init__.py"]
    tests --> modules["test_*.py modules"]
    pyproject --> pytest["pytest runner"]
    pytest --> init
    pytest --> modules
    modules --> kernel["AIOS Kernel\n(runtime/launch.py)"]
    modules --> managers["Resource Managers\n(aios/llm_core/, aios/memory/, ...)"]
```

Sources: [tests/__init__.py:1-1]()

### Performance Evaluation Utilities

For testing and benchmarking, AIOS includes performance measurement utilities in `aios/utils/calculator.py`.

- **`get_numbers_concurrent`**: Measures turnaround and waiting times for agents running in a `ThreadPoolExecutor` [aios/utils/calculator.py:18-29]().
- **`get_numbers_sequential`**: Measures metrics using a FIFO (First-In-First-Out) method to provide a baseline for comparison [aios/utils/calculator.py:64-77]().
- **`comparison`**: Analyzes the improvement of concurrent execution over sequential execution, calculating averages and percentiles (P90, P99) [aios/utils/calculator.py:121-139]().

Sources: [aios/utils/calculator.py:18-143]()

### Logging for Development

AIOS provides a pluggable logging system in `aios/utils/logger.py` to help developers debug different kernel subsystems:

- **`SchedulerLogger`**: Specifically for tracking scheduling events like "executing", "suspending", and "done" [aios/utils/logger.py:45-54]().
- **`AgentLogger`**: Tracks agent-specific lifecycles [aios/utils/logger.py:64-72]().
- **`LLMKernelLogger`**: Logs LLM kernel-level operations with specialized console formatting [aios/utils/logger.py:83-96]().

Log files are stored by default in `logs/` directory, organized by component [aios/utils/logger.py:57-60]().

Sources: [aios/utils/logger.py:13-121]()

---

## Workflow Summary

**Developer workflow from clone to commit**

```mermaid
sequenceDiagram
    participant dev as "Developer"
    participant venv as "Virtual Env"
    participant hooks as "pre-commit"
    participant pytest as "pytest"
    participant git as "git"

    dev->>venv: "pip install -r requirements.txt"
    dev->>venv: "pip install -r requirements-dev.txt"
    dev->>hooks: "pre-commit install"
    dev->>venv: "cp .env.example .env && fill keys"
    dev->>pytest: "pytest (verify baseline)"
    dev->>git: "git commit"
    git->>hooks: "trigger pre-commit hooks"
    hooks->>hooks: "trailing-whitespace"
    hooks->>hooks: "end-of-file-fixer"
    hooks->>hooks: "check-yaml"
    hooks->>hooks: "check-added-large-files"
    hooks->>hooks: "ruff linter"
    hooks-->>git: "pass → commit proceeds"
```

Sources: [.pre-commit-config.yaml:1-16](), [tests/__init__.py:1-1]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [aios/hooks/modules/agent.py](aios/hooks/modules/agent.py)
- [aios/llm_core/adapter.py](aios/llm_core/adapter.py)
- [aios/memory/context_injector.py](aios/memory/context_injector.py)
- [aios/memory/conversation_extractor.py](aios/memory/conversation_extractor.py)
- [aios/memory/memory_formatter.py](aios/memory/memory_formatter.py)
- [aios/scheduler/fifo_scheduler.py](aios/scheduler/fifo_scheduler.py)
- [aios/scheduler/rr_scheduler.py](aios/scheduler/rr_scheduler.py)
- [aios/storage/filesystem/lsfs.py](aios/storage/filesystem/lsfs.py)
- [aios/storage/filesystem/vector_db.py](aios/storage/filesystem/vector_db.py)
- [aios/syscall/syscall.py](aios/syscall/syscall.py)
- [requirements.txt](requirements.txt)
- [scripts/run_terminal.py](scripts/run_terminal.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and architectural concepts within the AIOS repository. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the AI Agent Operating System.

## Core Concepts

### AIOS Kernel
The central FastAPI server process that manages hardware-like resources (LLMs, Memory, Storage, Tools) for AI agents. It acts as an abstraction layer between agent applications and the underlying resource providers [README.md:20-22]().

### AIOS SDK (Cerebrum)
A client-side library used by agent developers to interact with the AIOS Kernel via system calls. It provides high-level APIs for LLM queries, memory persistence, and storage operations [README.md:22-23]().

### System Call (Syscall)
The primary communication mechanism between an agent and the kernel. Syscalls are encapsulated as objects (e.g., `LLMSyscall`, `StorageSyscall`) and dispatched through the `SyscallExecutor` [aios/syscall/syscall.py:34-46]().

## Architectural Components

### SyscallExecutor
The component responsible for the lifecycle of a system call. It generates unique PIDs for requests, adds them to the appropriate global request queues, and waits for the scheduler to signal completion [aios/syscall/syscall.py:34-159]().

### Scheduler
The kernel component that polls request queues and dispatches them to resource managers. AIOS supports multiple scheduling algorithms:
*   **FIFOScheduler**: Processes tasks in First-In-First-Out order [aios/scheduler/fifo_scheduler.py:33-57]().
*   **RRScheduler**: A Round Robin scheduler that allocates fixed time slices to tasks, supporting context switching for LLM generation [aios/scheduler/rr_scheduler.py:32-58]().

### LLM Adapter
A unified interface for interacting with various LLM backends (OpenAI, Anthropic, Ollama, HuggingFace Local). it handles load balancing and routing across multiple model endpoints [aios/llm_core/adapter.py:60-90]().

### LSFS (Local Semantic File System)
An LLM-enhanced file system that supports natural language queries, versioning via Redis, and semantic search via vector databases [aios/storage/filesystem/lsfs.py:34-64]().

## Natural Language Space to Code Entity Space

The following diagrams map conceptual system operations to specific classes and functions within the codebase.

### Syscall Dispatch Flow
This diagram shows how a Natural Language request from an agent is transformed into a code-level Syscall and routed through the kernel.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Write a summary of this file'"]
    end

    subgraph "Code Entity Space"
        B["cerebrum.storage.apis.write()"]
        C["aios.syscall.syscall.SyscallExecutor"]
        D["aios.syscall.storage.StorageSyscall"]
        E["aios.hooks.stores._global.global_storage_req_queue_add_message()"]
        F["aios.scheduler.base.BaseScheduler"]
        G["aios.storage.storage.StorageManager"]

        A --> B
        B -- "Syscall Request" --> C
        C -- "instantiate" --> D
        D -- "enqueue" --> E
        E -- "poll" --> F
        F -- "dispatch" --> G
    end
```
**Sources:** [aios/syscall/syscall.py:55-68](), [aios/syscall/syscall.py:116-129](), [aios/scheduler/fifo_scheduler.py:59-97](), [README.md:25-29]()

### Personalization Pipeline
This diagram maps the conceptual "Personalization" of an agent to the specific classes that handle memory injection and extraction.

```mermaid
graph LR
    subgraph "Natural Language Space"
        User["'What did I say yesterday?'"]
    end

    subgraph "Code Entity Space"
        CI["aios.memory.context_injector.ContextInjector"]
        MM["aios.memory.manager.MemoryManager"]
        MF["aios.memory.memory_formatter.format_memory()"]
        CE["aios.memory.conversation_extractor.ConversationExtractor"]
        MN["aios.memory.note.MemoryNote"]

        User --> CI
        CI -- "retrieve_memory" --> MM
        MM -- "results" --> MF
        MF -- "system_message" --> CI
        CI -- "inject into" --> LLMQuery
        
        LLMResponse --> CE
        CE -- "create" --> MN
        MN -- "add_memory" --> MM
    end
```
**Sources:** [aios/memory/context_injector.py:22-30](), [aios/memory/conversation_extractor.py:18-24](), [aios/memory/conversation_extractor.py:113-127](), [aios/memory/context_injector.py:127-140]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Agent Factory** | A module that manages the lifecycle of agent processes, using a `ThreadPoolExecutor` to run agent code. | [aios/hooks/modules/agent.py:15-17]() |
| **Auto-Inject** | A feature in the `ContextInjector` that automatically retrieves relevant memories and prepends them to LLM prompts. | [aios/memory/context_injector.py:43-46]() |
| **Batch Interval** | The time window (in seconds) during which the `FIFOScheduler` collects multiple LLM requests to process them as a single batch. | [aios/scheduler/fifo_scheduler.py:70-85]() |
| **Context Manager** | A component (e.g., `SimpleContextManager`) that saves and restores the KV-cache or internal state of an LLM during context switching. | [aios/llm_core/adapter.py:112-112]() |
| **Memory Note** | The standardized data structure for storing a piece of information in the memory system, including content, metadata, and category. | [aios/memory/conversation_extractor.py:113-117]() |
| **Router Strategy** | The logic used by `LLMAdapter` to select an LLM backend, such as `Sequential` (Round Robin) or `Smart` (Cost/Performance optimized). | [aios/llm_core/adapter.py:132-143]() |
| **Time Slice** | The maximum duration an agent's task is allowed to run on the LLM before the `RRScheduler` performs a context switch. | [aios/scheduler/rr_scheduler.py:58-59]() |
| **Vector DB Backend** | The underlying storage for semantic search, supporting `ChromaDB` or `QdrantDB`. | [aios/storage/filesystem/vector_db.py:10-184]() |

## Data Structures

### Syscall Response Metrics
When a syscall completes, the `SyscallExecutor` returns a dictionary containing the response and performance metrics:
*   `response`: The actual output from the resource manager.
*   `start_times`: List of timestamps when execution phases started.
*   `end_times`: List of timestamps when execution phases ended.
*   `waiting_times`: Duration spent in the request queue.
*   `turnaround_times`: Total time from creation to completion.

**Sources:** [aios/syscall/syscall.py:153-159]()

### LLM Configuration (`LLMConfig`)
A dataclass used to define backend settings:
*   `name`: Model identifier (e.g., "gpt-4o").
*   `backend`: Provider type (e.g., "openai", "ollama", "hflocal").
*   `max_gpu_memory`: Resource limit for local models.
*   `api_key`: Authentication token for cloud providers.

**Sources:** [aios/llm_core/adapter.py:32-58]()

**Sources:**
* [README.md:12-23]()
* [aios/syscall/syscall.py:34-159]()
* [aios/llm_core/adapter.py:32-143]()
* [aios/scheduler/fifo_scheduler.py:33-98]()
* [aios/scheduler/rr_scheduler.py:32-59]()
* [aios/memory/context_injector.py:22-140]()
* [aios/memory/conversation_extractor.py:18-127]()
* [aios/storage/filesystem/lsfs.py:34-64]()
* [aios/hooks/modules/agent.py:15-17]()