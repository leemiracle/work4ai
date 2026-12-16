<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · page 5 Agent Development · fetched 2026-11-16 -->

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

