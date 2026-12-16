<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 3 Resource Management · fetched 2026-11-16 -->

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

