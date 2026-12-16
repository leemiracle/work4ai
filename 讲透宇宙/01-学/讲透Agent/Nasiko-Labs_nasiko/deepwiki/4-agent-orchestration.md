<!-- source: DeepWiki mcp.deepwiki.com · repo Nasiko-Labs/nasiko · page 4 Agent Orchestration · fetched 2026-11-13 -->

# Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-gateway/router/src/config/settings.py](agent-gateway/router/src/config/settings.py)
- [orchestrator/agent_builder.py](orchestrator/agent_builder.py)
- [orchestrator/config.py](orchestrator/config.py)
- [orchestrator/instrumentation_injector.py](orchestrator/instrumentation_injector.py)
- [orchestrator/redis_stream_listener.py](orchestrator/redis_stream_listener.py)

</details>



The Agent Orchestration subsystem is responsible for the end-to-end lifecycle of autonomous agents within the Nasiko platform. It manages the transition from raw source code (uploaded via the Backend API) to functional, instrumented, and networked containers or pods. The orchestration layer ensures that every agent is injected with necessary observability tools, correctly registered with the Kong API Gateway, and deployed into the appropriate environment (Docker Compose or Kubernetes).

### Orchestration Pipeline Overview

The deployment pipeline is asynchronous and event-driven, primarily coordinated through Redis Streams.

1.  **Trigger**: The `nasiko-backend` writes a deployment command to the `orchestration:commands` Redis stream [orchestrator/redis_stream_listener.py:35-35]().
2.  **Consumption**: A listener (`RedisStreamListener` or `K8sBuildWorker`) picks up the message and initiates the build process [orchestrator/redis_stream_listener.py:119-129]().
3.  **Instrumentation**: The `InstrumentationInjector` modifies the agent's source code to include OpenTelemetry/LangTrace tracing [orchestrator/instrumentation_injector.py:18-19]().
4.  **Build & Deploy**: The system builds a Docker image and deploys it using either local Docker commands or Helm charts for Kubernetes [orchestrator/agent_builder.py:71-77]().
5.  **Registration**: Once healthy, the agent is registered in the `RegistryManager`, making it discoverable by the Router Service [orchestrator/agent_builder.py:81-83]().

#### Orchestration Flow: Command to Container

This diagram illustrates how natural language deployment requests move through code entities to result in a running agent.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User uploads Agent ZIP"]
    end

    subgraph "Code Entity Space: Backend"
        B_API["nasiko-backend"]
        R_Stream[("Redis Stream: orchestration:commands")]
    end

    subgraph "Code Entity Space: Orchestrator"
        RSL["RedisStreamListener"]
        AB["AgentBuilder"]
        II["InstrumentationInjector"]
        RM["RegistryManager"]
    end

    subgraph "Infrastructure"
        D_Eng["Docker Engine / K8s"]
        Agent_C["Agent Container"]
    end

    User --> B_API
    B_API -- "XADD" --> R_Stream
    R_Stream -- "xreadgroup()" --> RSL
    RSL -- "process_message()" --> AB
    AB -- "inject_langtrace_config()" --> II
    AB -- "docker build/run" --> D_Eng
    D_Eng --> Agent_C
    AB -- "update_agent_registry()" --> RM
```

**Sources:**
*   [orchestrator/redis_stream_listener.py:27-46]()
*   [orchestrator/agent_builder.py:20-28]()
*   [orchestrator/instrumentation_injector.py:12-16]()

---

### Deployment Modes

Nasiko supports two primary orchestration modes depending on the environment configuration. Both modes share the same logical flow but differ in their underlying execution engine.

#### 1. Docker Compose Mode
In local development or single-node setups, the `RedisStreamListener` uses the `AgentBuilder` to interact directly with the local Docker daemon. It manages the `agents-net` bridge network to ensure agents can communicate with the platform core [orchestrator/config.py:11-13]().

For details, see [Redis Stream Listener and Docker Orchestrator](#4.1).

#### 2. Kubernetes Mode
For production-grade scaling, the `K8sBuildWorker` replaces the standard listener. It leverages remote BuildKit for image construction and pushes images to a private registry (like Harbor). Deployment is handled via Helm, placing agents into a managed cluster environment.

For details, see [Kubernetes Build Worker](#4.2).

---

### Core Orchestration Components

The following table describes the primary classes involved in the orchestration logic:

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `RedisStreamListener` | `orchestrator/redis_stream_listener.py` | Consumes messages from Redis and manages agent status updates [orchestrator/redis_stream_listener.py:27-28](). |
| `AgentBuilder` | `orchestrator/agent_builder.py` | High-level coordinator for validation, building, and deployment [orchestrator/agent_builder.py:20-21](). |
| `InstrumentationInjector` | `orchestrator/instrumentation_injector.py` | Injects `langtrace_config.py` and modifies `main.py` imports [orchestrator/instrumentation_injector.py:12-13](). |
| `RegistryManager` | `orchestrator/registry_manager.py` | Synchronizes the state of deployed agents with the Kong Service Registry. |
| `Config` | `orchestrator/config.py` | Manages environment variables for networks, ports, and external API keys [orchestrator/config.py:9-30](). |

#### Component Interaction Diagram

This diagram maps the internal orchestration components to their respective code files and methods.

```mermaid
sequenceDiagram
    participant R as Redis (orchestration:commands)
    participant L as RedisStreamListener [orchestrator/redis_stream_listener.py]
    participant B as AgentBuilder [orchestrator/agent_builder.py]
    participant I as InstrumentationInjector [orchestrator/instrumentation_injector.py]

    R->>L: xreadgroup()
    L->>L: process_message()
    L->>B: build_and_deploy_agent()
    B->>I: inject_langtrace_config()
    I-->>B: main.py modified
    B->>B: _build_instrumented_image()
    B->>B: _deploy_agent()
    B->>L: return Success/Failure
    L->>R: xack()
```

**Sources:**
*   [orchestrator/redis_stream_listener.py:119-150]()
*   [orchestrator/agent_builder.py:104-149]()
*   [orchestrator/instrumentation_injector.py:18-49]()
*   [orchestrator/config.py:9-30]()

---

