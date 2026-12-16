<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 9 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.nasiko-local.env.example](.nasiko-local.env.example)
- [README.md](README.md)
- [agent-gateway/registry/registry.py](agent-gateway/registry/registry.py)
- [agent-gateway/router/src/core/routing_engine.py](agent-gateway/router/src/core/routing_engine.py)
- [agent-gateway/router/tests/test_minimax_provider.py](agent-gateway/router/tests/test_minimax_provider.py)
- [agents/a2a-compliance-checker/src/__main__.py](agents/a2a-compliance-checker/src/__main__.py)
- [app/utils/agentcard_generator/agent.py](app/utils/agentcard_generator/agent.py)
- [app/utils/observability/tracing_utils.py](app/utils/observability/tracing_utils.py)
- [docker-compose.local.yml](docker-compose.local.yml)
- [orchestrator/agent_builder.py](orchestrator/agent_builder.py)
- [orchestrator/redis_stream_listener.py](orchestrator/redis_stream_listener.py)
- [uv.lock](uv.lock)

</details>



This page provides a comprehensive reference for codebase-specific terminology, domain concepts, and architectural components within the Nasiko platform. It serves as a technical bridge for onboarding engineers to understand the relationship between system concepts and their underlying code entities.

## Core System Concepts

### Agent (A2A Agent)
In Nasiko, an **Agent** is a microservice that adheres to the **A2A (Agent-to-Agent)** protocol. Every agent must expose a specific set of JSON-RPC endpoints and define its capabilities via an `AgentCard`. Agents are containerized and dynamically managed by the platform.

*   **Implementation:** Agents are typically built using the `a2a-server` library [uv.lock:40-41]().
*   **Data Model:** The `AgentCard` defines the agent's name, version, and skills [agents/a2a-compliance-checker/src/__main__.py:62-71]().
*   **Discovery:** Agents are discovered by the `kong-service-registry` and made accessible via the Kong Gateway [agent-gateway/registry/registry.py:207-219]().

### AgentCard
A structured JSON metadata file (or Python object) that describes an agent's identity and capabilities. It is the primary data source for the **Router Service** to determine which agent can handle a specific user query.

*   **Key Fields:** `name`, `description`, `capabilities` (e.g., streaming), and `skills` (a list of `AgentSkill` objects) [agents/a2a-compliance-checker/src/__main__.py:48-71]().
*   **Generation:** The `AgentCardGeneratorAgent` uses LLMs and AST parsing to automatically generate these files from raw agent source code [app/utils/agentcard_generator/agent.py:23-28]().

### Routing Engine
The intelligence component responsible for mapping a natural language user query to the most relevant agent(s). It employs a two-stage pipeline: semantic search followed by LLM-based reasoning.

*   **Stage 1 (Semantic Search):** Uses FAISS and `OpenAIEmbeddings` to shortlist agents based on `AgentCard` descriptions [agent-gateway/router/src/core/routing_engine.py:194-200]().
*   **Stage 2 (LLM Decision):** A `ChatOpenAI` instance (or other provider) analyzes the shortlist and conversation history to make a final selection [agent-gateway/router/src/core/routing_engine.py:112-116]().

## Architectural Components

### Intelligence Space to Code Entity Mapping
The following diagram bridges the abstract "Intelligence" concepts to the specific Python classes and services that implement them.

**Title: Intelligence Logic to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        ConvHist["Conversation History"]
    end

    subgraph "Code Entity Space (router-service)"
        RE["RoutingEngine Class"]
        RO["RouterOutput Entity"]
        SS["_semantic_search_with_reranking"]
        LLMR["_llm_route"]
    end

    subgraph "Infrastructure Space"
        FAISS_DB["FAISS Vector Store"]
        LLM_Prov["LLM Provider (OpenAI/MiniMax)"]
    end

    UserQuery --> RE
    ConvHist --> RE
    RE --> SS
    SS --> FAISS_DB
    SS --> LLMR
    LLMR --> LLM_Prov
    LLMR --> RO
```
**Sources:** [agent-gateway/router/src/core/routing_engine.py:27-116](), [agent-gateway/router/src/entities.py:18-18]().

### Orchestrator
The subsystem responsible for the lifecycle of agents, including building Docker images, injecting observability, and deploying containers to the network.

*   **Redis Stream Listener:** Monitors the `orchestration:commands` stream for `deploy_agent` or `update_agent` tasks [orchestrator/redis_stream_listener.py:35-37]().
*   **Agent Builder:** Handles the physical creation of the agent's environment, including temporary directory management and Docker commands [orchestrator/agent_builder.py:20-27]().
*   **Instrumentation Injector:** Automatically modifies agent `Dockerfiles` to include OpenTelemetry and Phoenix tracing [orchestrator/agent_builder.py:26-26]().

### Orchestration Data Flow
This diagram illustrates how a high-level deployment command moves from the backend through the orchestration logic into the running container state.

**Title: Orchestration Command Flow**
```mermaid
graph LR
    subgraph "Backend API"
        B_API["nasiko-backend"]
        R_Stream["Redis Stream: orchestration:commands"]
    end

    subgraph "Orchestrator Service"
        RSL["RedisStreamListener"]
        AB["AgentBuilder"]
        II["InstrumentationInjector"]
    end

    subgraph "Runtime Environment"
        D_Daemon["Docker Daemon / K8s API"]
        Agent_C["Agent Container"]
    end

    B_API -- "LPUSH" --> R_Stream
    R_Stream -- "XREADGROUP" --> RSL
    RSL -- "build_and_deploy_agent" --> AB
    AB -- "inject" --> II
    AB -- "docker run" --> D_Daemon
    D_Daemon --> Agent_C
```
**Sources:** [orchestrator/redis_stream_listener.py:119-129](), [orchestrator/agent_builder.py:104-149](), [docker-compose.local.yml:47-82]().

## Technical Terms & Abbreviations

| Term | Definition | Key Code Pointer |
| :--- | :--- | :--- |
| **A2A** | Agent-to-Agent protocol; a standard for inter-agent communication using JSON-RPC. | [uv.lock:27-28]() |
| **FAISS** | Facebook AI Similarity Search; used for vector-based agent discovery. | [agent-gateway/router/src/core/routing_engine.py:15-15]() |
| **Kong Registry** | A service that monitors the container environment and registers agents as Kong Upstreams. | [agent-gateway/registry/registry.py:52-56]() |
| **MiniMax** | An alternative LLM provider supported for both routing and agent execution. | [agent-gateway/router/tests/test_minimax_provider.py:12-14]() |
| **Phoenix** | Arize Phoenix; the platform used for LLM observability and tracing. | [app/utils/observability/tracing_utils.py:12-12]() |
| **Tracing Injector** | Utility that modifies agent build contexts to add OpenTelemetry auto-instrumentation. | [orchestrator/redis_stream_listener.py:23-25]() |

## Domain Concepts

### Agent Skill
A granular capability of an agent. An agent can have multiple skills, each defined by a name, description, and examples.
*   **Source:** Defined in the `AgentSkill` class and used within `AgentCard` [agents/a2a-compliance-checker/src/__main__.py:48-59]().

### Semantic Reranking
A process where the `RoutingEngine` refines its initial search results by comparing the query and conversation history against the agent's full metadata using cosine similarity.
*   **Source:** Implemented in `_rerank_agents` [agent-gateway/router/src/core/routing_engine.py:134-170]().

### Instrumentation Injection
The process of automatically adding observability code to an agent during the build phase without requiring the developer to manually add tracing logic.
*   **Source:** Orchestrated by `AgentBuilder` using the `InstrumentationInjector` [orchestrator/agent_builder.py:26-30]().
*   **Bootstrap:** The injected code calls `bootstrap_tracing` at runtime [app/utils/observability/tracing_utils.py:19-33]().

### Network Layers
Nasiko uses isolated Docker networks to separate core infrastructure from dynamic agents:
*   `app-network`: Used for core services like `mongodb`, `redis`, and `nasiko-backend` [docker-compose.local.yml:19-20]().
*   `agents-net`: A dedicated network where agents are deployed and where the `kong-gateway` communicates with them [docker-compose.local.yml:191-192]().

**Sources:**
*   Agent definitions and A2A: [agents/a2a-compliance-checker/src/__main__.py:7-19](), [uv.lock:40-41]()
*   Routing and FAISS: [agent-gateway/router/src/core/routing_engine.py:27-116]()
*   Orchestration and Redis: [orchestrator/redis_stream_listener.py:27-48](), [orchestrator/agent_builder.py:20-48]()
*   Observability and Phoenix: [app/utils/observability/tracing_utils.py:19-78]()
*   Infrastructure and Networking: [docker-compose.local.yml:1-221]()