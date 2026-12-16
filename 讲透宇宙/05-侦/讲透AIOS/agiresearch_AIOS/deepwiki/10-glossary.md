<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 10 Glossary · fetched 2026-11-16 -->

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