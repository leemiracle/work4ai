<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 5 Agent System · fetched 2026-11-16 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/openhuman-app/src/lib.rs](crates/openhuman-app/src/lib.rs)
- [crates/openhuman-app/src/main.rs](crates/openhuman-app/src/main.rs)
- [crates/openhuman-core/src/agent/README.md](crates/openhuman-core/src/agent/README.md)
- [crates/openhuman-core/src/agent/harness_init/mod.rs](crates/openhuman-core/src/agent/harness_init/mod.rs)
- [crates/openhuman-core/src/agent/harness_init/ops.rs](crates/openhuman-core/src/agent/harness_init/ops.rs)
- [crates/openhuman-core/src/agent/harness_init/registry.rs](crates/openhuman-core/src/agent/harness_init/registry.rs)
- [crates/openhuman-core/src/core/jsonrpc.rs](crates/openhuman-core/src/core/jsonrpc.rs)
- [crates/openhuman-core/src/core/runtime/builder.rs](crates/openhuman-core/src/core/runtime/builder.rs)
- [crates/openhuman-core/src/core/runtime/context.rs](crates/openhuman-core/src/core/runtime/context.rs)
- [crates/openhuman-core/src/skills/catalog/mod.rs](crates/openhuman-core/src/skills/catalog/mod.rs)
- [crates/openhuman-core/src/skills/catalog/stub.rs](crates/openhuman-core/src/skills/catalog/stub.rs)
- [crates/openhuman-embed/README.md](crates/openhuman-embed/README.md)
- [crates/openhuman-embed/src/harness/error.rs](crates/openhuman-embed/src/harness/error.rs)
- [crates/openhuman-embed/src/harness/mod.rs](crates/openhuman-embed/src/harness/mod.rs)
- [crates/openhuman-embed/tests/harness_embed.rs](crates/openhuman-embed/tests/harness_embed.rs)
- [gitbooks/developing/architecture/agent-harness.md](gitbooks/developing/architecture/agent-harness.md)
- [gitbooks/features/model-routing/README.md](gitbooks/features/model-routing/README.md)
- [gitbooks/features/model-routing/local-ai.md](gitbooks/features/model-routing/local-ai.md)
- [gitbooks/features/model-routing/local-and-byok-models.md](gitbooks/features/model-routing/local-and-byok-models.md)
- [gitbooks/features/native-tools/agent-coordination.md](gitbooks/features/native-tools/agent-coordination.md)

</details>



The **Agent System** is the core orchestration layer of OpenHuman. It coordinates how Large Language Models (LLMs) interact with the local system through tools, manages conversation state across turns, and handles autonomous behaviors like hierarchical delegation, routing, and approvals [gitbooks/developing/architecture/agent-harness.md:78-80]().

The system is built around the shared `tinyagents` agent-loop harness and the top-level conversation runtime, bridging model inference with host capabilities [gitbooks/developing/architecture/agent-harness.md:30-44]().

## Architecture Overview

The architecture follows a modular pattern where execution logic is decoupled from agent definitions and underlying AI providers. The agent runner drives turns through the `tinyagents` crate family [gitbooks/developing/architecture/agent-harness.md:68-76]().

### Key Components

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Agent Runtime** | `Agent`, `AgentBuilder` | Top-level conversation runtime and entry point for any chat turn [crates/openhuman-core/src/agent/README.md:7-8]() |
| **Definitions** | `AgentDefinition`, `AgentDefinitionRegistry` | Sub-agent archetypes loaded from built-ins and workspace TOML [crates/openhuman-core/src/agent/README.md:9-9]() |
| **TinyAgents Seam** | `run_turn_via_tinyagents_shared` | Shared turn loop handling tool execution, middleware, and stop hooks [gitbooks/developing/architecture/agent-harness.md:30-44]() |
| **Subagent Runner** | `run_subagent` | Executes hierarchical sub-agents from a parent tool loop [crates/openhuman-core/src/agent/README.md:8-8]() |

### System Data Flow

The following diagrams illustrate how the system translates high-level agent concepts into specific code entities during execution.

**Diagram: Agent Construction & Configuration Space**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Def["agent.toml (archetype)"]
        PromptMD["prompt.md"]
    end

    subgraph "Code Entity Space"
        REG["AgentDefinitionRegistry [crates/openhuman-core/src/agent/README.md]"]
        AB["AgentBuilder [crates/openhuman-core/src/agent/README.md]"]
        A["Agent [crates/openhuman-core/src/agent/README.md]"]
        PROV["TurnModelSource [crates/openhuman-core/src/agent/README.md]"]
    end

    Def --> REG
    PromptMD --> REG
    REG -- "provides definition" --> AB
    PROV -- "builds ChatModel" --> AB
    AB -- "build()" --> A
```
Sources: [crates/openhuman-core/src/agent/README.md:7-9](), [gitbooks/developing/architecture/agent-harness.md:30-44]()

**Diagram: The Turn Execution Loop**
```mermaid
graph TD
    subgraph "Turn Lifecycle"
        Turn["Agent::turn() [crates/openhuman-core/src/agent/README.md]"]
        TinyRunner["tinyagents turn_runner [gitbooks/developing/architecture/agent-harness.md]"]
        Execute["Tool Execution [crates/openhuman-core/src/agent/README.md]"]
    end

    subgraph "External Interfaces"
        LLM["ChatModel (OpenAI/Ollama/Claude) [gitbooks/developing/architecture/agent-harness.md]"]
        Tools["Tool Trait (tinytools) [gitbooks/developing/architecture/agent-harness.md]"]
    end

    Turn -- "ChatRequest" --> LLM
    LLM -- "Raw Output" --> TinyRunner
    TinyRunner -- "Parsed Tool Call" --> Execute
    Execute -- "execute()" --> Tools
    Tools -- "ToolResult" --> TinyRunner
    TinyRunner -- "Final Response" --> Turn
```
Sources: [gitbooks/developing/architecture/agent-harness.md:30-76](), [crates/openhuman-core/src/agent/README.md:7-16]()

## Agent Session & Turn Execution

The agent turn execution path drives every interaction through the `tinyagents` 2.1 agent-loop harness via adapter seams [gitbooks/developing/architecture/agent-harness.md:30-36](). It handles transcript JSONL persistence, system prompt construction, context injection, provider iteration loops, and tool execution while streaming progress events.

For details, see [Agent Session & Turn Execution](#5.1).

Sources: [gitbooks/developing/architecture/agent-harness.md:30-44](), [crates/openhuman-core/src/agent/README.md:7-10]()

## Agent Definitions, Profiles & Sub-agent Delegation

OpenHuman uses data-driven archetypes and profiles to configure agent behavior. Sub-agent delegation and parallel fan-out graphs utilize tinyagents graph execution layers and persistent task ledgers [gitbooks/developing/architecture/agent-harness.md:46-63]().

For details, see [Agent Definitions, Profiles & Sub-agent Delegation](#5.2).

Sources: [gitbooks/developing/architecture/agent-harness.md:46-63](), [crates/openhuman-core/src/agent/README.md:9-10]()

## Context Management & TokenJuice Compaction

To manage token limits and maintain performance, the context pipeline handles summarization, microcompaction strategies, and tool-output compression via `tinyjuice` / TokenJuice before data enters the model's context window [crates/openhuman-core/src/agent/README.md:25-43]().

For details, see [Context Management & TokenJuice Compaction](#5.3).

Sources: [crates/openhuman-core/src/agent/README.md:25-43](), [gitbooks/developing/architecture/agent-harness.md:39-42]()

## Inference Providers, Model Routing & Workloads

Inference is managed through a provider factory and an automatic model router that maps task hints (`hint:reasoning`, `hint:fast`, `hint:vision`, `hint:code`) to appropriate cloud endpoints, local runtimes, or subprocess providers [gitbooks/features/model-routing/README.md:14-43]().

For details, see [Inference Providers, Model Routing & Workloads](#5.4).

Sources: [gitbooks/features/model-routing/README.md:14-43](), [gitbooks/features/model-routing/local-ai.md:16-25]()

## Approval Gate & Human-in-the-Loop

The approval gate subsystem evaluates tool execution requests against safety policies, manages permission prompts, parks live runs on plan reviews, and provides RPC surfaces for the UI to resolve approval cards [crates/openhuman-core/src/agent/README.md:35-47]().

For details, see [Approval Gate & Human-in-the-Loop](#5.5).

Sources: [crates/openhuman-core/src/agent/README.md:35-47]()

## Learning, Experience & User Profile

The learning subsystem executes background reflection, tracks tool outcomes, builds user profiles from transcripts, and updates learned-context prompt sections through subconscious awareness loops [crates/openhuman-core/src/agent/README.md:27-45]().

For details, see [Learning, Experience & User Profile](#5.6).

Sources: [crates/openhuman-core/src/agent/README.md:27-45]()

---

