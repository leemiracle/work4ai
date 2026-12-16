<!-- source: DeepWiki mcp.deepwiki.com · repo agiresearch/AIOS · extra page Memory Providers · fetched 2026-11-16 -->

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

