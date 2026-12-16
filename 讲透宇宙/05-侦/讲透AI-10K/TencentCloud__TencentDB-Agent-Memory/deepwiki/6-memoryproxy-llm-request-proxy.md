<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 6 MemoryProxy: LLM Request Proxy · fetched 2026-11-19 -->

# MemoryProxy: LLM Request Proxy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [INSTALL.md](INSTALL.md)

</details>



MemoryProxy is a high-performance interception service designed to bridge coding agents (such as Claude Code, CodeBuddy, Hermes, and OpenClaw) with the TencentDB Agent Memory ecosystem. It acts as a transparent LLM gateway that injects memory, skills, and knowledge context into outbound prompts while capturing dialogue for the memory extraction pipeline.

### Core Responsibilities

*   **Request Interception**: Captures LLM requests from coding agents via protocol-specific adapters [MemoryProxy/src/proxy/agent-adapters/index.ts:1-20]().
*   **Context Injection**: Orchestrates the `InjectionPipeline` to augment prompts with L1-L3 memories, Skill SOPs, and Wiki/CodeGraph tools [MemoryProxy/src/proxy/injection/pipeline.ts:25-60]().
*   **Dialogue Capture**: Forwards conversation turns to MemoryCore for L0 recording and subsequent processing [MemoryProxy/src/proxy/injection/pipeline.ts:180-200]().
*   **Upstream Routing**: Forwards the final augmented request to configured providers (Anthropic, OpenAI, or compatible APIs) [MemoryProxy/src/proxy/cost-guard/index.ts:10-30]().

### Service Architecture

The proxy sits between the Agent CLI/Plugin and the Upstream LLM, communicating with MemoryCore for metadata and memory assets.

**System Integration Diagram**
```mermaid
graph TD
    subgraph "CodingAgentSpace"["Coding Agent Space"]
        CC["Claude Code CLI"]
        CB["CodeBuddy IDE"]
OC["OpenClaw / Hermes Plugin"]
    end

    subgraph "MemoryProxy"["MemoryProxy (Port 8096)"]
        Adapter["AgentAdapters (claude-code, codebuddy, default)"]
        Pipeline["InjectionPipeline (parse -> execute -> serialize)"]
        SessMgr["SessionManager (Team/Agent/Task binding)"]
        CG["CostGuard (Routing & Rate Limiting)"]
    end

    subgraph "MemoryCoreSpace"["MemoryCore Space (Port 8420)"]
        Core["MemoryCore API (/v3/meta, /recall)"]
        L0["L0 Capture (agent_end hook)"]
    end

    CC -->|"Anthropic Protocol"| Adapter
    CB -->|"OpenAI Protocol"| Adapter
    Adapter --> Pipeline
    Pipeline <--- SessMgr
    Pipeline -->|"Fetch Context"| Core
    Pipeline -->|"Record Turn"| L0
    Pipeline --> CG
    CG -->|"Augmented Request"| Upstream["Upstream LLM (Anthropic/OpenAI)"]
```
Sources: [MemoryProxy/src/proxy/agent-adapters/index.ts:1-30](), [MemoryProxy/src/proxy/injection/pipeline.ts:10-50](), [INSTALL.md:52-60]()

### Key Subsystems

#### 1. Injection Pipeline
The `InjectionPipeline` is the heart of MemoryProxy. It transforms a raw LLM request into an `AgentContext`, executes a series of registered hooks (injectors), and serializes the result back to the agent's protocol [MemoryProxy/src/proxy/injection/pipeline.ts:25-45](). It supports various `InjectionPoint` anchors (e.g., `before_prompt_build`, `after_message_write`) and handles cache strategies like `session_init` or `hybrid`. It coordinates injectors such as `skill-injector`, `tdai-l1-recall-injector`, and `knowledge-tools-injector`.

For details, see [Injection Pipeline](#6.1).

#### 2. Session Management and Agent Adapters
MemoryProxy maintains session state to bind agent interactions to specific **Team/Agent/Task** triples. It uses `AskUserQuestion` (for Claude Code) or form-based pickers (for CodeBuddy) to initialize sessions [INSTALL.md:153-172](). The `AgentAdapter` layer handles the translation between different wire formats (Anthropic vs. OpenAI) via dedicated adapters for `claude-code`, `codebuddy`, and `hermes` [MemoryProxy/src/proxy/agent-adapters/index.ts:10-25]().

For details, see [Session Management and Agent Adapters](#6.2).

#### 3. Cost Guard and Observability
To ensure production stability, the proxy includes `CostGuard` for per-agent model routing and TPM/QPM rate limiting [MemoryProxy/src/proxy/cost-guard/index.ts:10-30](). It provides deep observability through Opik/Langfuse tracing and ClickHouse usage reporting, allowing developers to monitor the "hidden" overhead of memory injection. It also performs health checks to handle multi-node degraded modes, switching between COS and process-local storage as needed.

For details, see [Cost Guard, Rate Limiting, and Observability](#6.3).

### Component Mapping

| System Concept | Code Entity / File | Role |
| :--- | :--- | :--- |
| **Protocol Adapter** | `BaseAgentAdapter` [MemoryProxy/src/proxy/agent-adapters/base.ts]() | Interface for parsing/serializing agent-specific LLM requests. |
| **Context Injector** | `HookRegistry` [MemoryProxy/src/proxy/injection/hooks/registry.ts]() | Registry for L1/L2/L3 memory and skill injection logic. |
| **Session Store** | `SessionManager` [MemoryProxy/src/proxy/session/manager.ts]() | Manages session-to-metadata (Team/Agent/Task) mapping. |
| **Upstream Router** | `CostGuard` [MemoryProxy/src/proxy/cost-guard/index.ts]() | Handles model routing, rate limits, and cost tracking. |

### Data Flow: Request Lifecycle

This diagram illustrates how a request is processed through the proxy's internal code structures, bridging the protocol gap to the memory space.

**Request Processing Sequence**
```mermaid
sequenceDiagram
    participant Agent as "Agent CLI (e.g. Claude Code)"
    participant Adapter as "ClaudeCodeAdapter"
    participant Pipeline as "InjectionPipeline"
    participant Hooks as "HookRegistry (Injectors)"
    participant Core as "MemoryCore /recall"

    Agent->>Adapter: POST /claude-code/default/messages
    Adapter->>Pipeline: parse(request) -> AgentContext
    Pipeline->>Hooks: executeHooks(InjectionPoint.BEFORE_PROMPT)
    Hooks->>Core: fetch(L1/L2/L3/Skills)
    Core-->>Hooks: Context Strings (Memory/SOPs)
    Hooks-->>Pipeline: Updated AgentContext
    Pipeline->>Agent: serialize(AgentContext) -> Forward to Upstream
```

Sources:
*   [MemoryProxy/src/proxy/agent-adapters/index.ts:1-50]()
*   [MemoryProxy/src/proxy/injection/pipeline.ts:1-100]()
*   [MemoryProxy/src/proxy/session/manager.ts:1-40]()
*   [INSTALL.md:52-60]()

---

