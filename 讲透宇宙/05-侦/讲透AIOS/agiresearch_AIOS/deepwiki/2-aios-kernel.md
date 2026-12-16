<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 2 AIOS Kernel · fetched 2026-11-16 -->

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

