<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 1 Overview · fetched 2026-11-16 -->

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

