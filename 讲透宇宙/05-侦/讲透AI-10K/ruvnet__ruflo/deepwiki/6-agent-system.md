<!-- source: DeepWiki mcp.deepwiki.com · repo ruvnet/ruflo · page 6 Agent System · fetched 2026-11-19 -->

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [v3/@claude-flow/cli/agents/architect.yaml](v3/@claude-flow/cli/agents/architect.yaml)
- [v3/@claude-flow/cli/agents/coder.yaml](v3/@claude-flow/cli/agents/coder.yaml)
- [v3/@claude-flow/cli/agents/reviewer.yaml](v3/@claude-flow/cli/agents/reviewer.yaml)
- [v3/@claude-flow/cli/agents/security-architect.yaml](v3/@claude-flow/cli/agents/security-architect.yaml)
- [v3/@claude-flow/cli/agents/tester.yaml](v3/@claude-flow/cli/agents/tester.yaml)

</details>



This page describes Ruflo's agent system: the architecture of its 60+ specialized agent types, their lifecycle management via MCP tools, and the coordination protocols used to manage multi-agent swarms. Ruflo operates on a "Ledger vs. Executor" model where the agent system tracks state and intent while the underlying LLM (Claude or Codex) performs the implementation [AGENTS.md:102-108]().

For detailed documentation, refer to the following child pages:
- **[Agent Types and Configuration](#6.1)** — Agent capabilities, optimizations, and execution cores.
- **[Swarm Orchestration](#6.2)** — Topologies, message bus, consensus protocols, and parallel execution.
- **[Hive-Mind and Workflows](#6.3)** — Command and MCP tools, sybil protections, and task orchestration.
- **[Dual-Mode Collaboration](#6.4)** — Claude + Codex collaboration, adapters, and `AGENTS.md` generation.

---

## The Execution Model: Orchestrator vs. Executor

In Ruflo, an **agent** is a specialized role definition that operates within a session. The system maintains a strict division of labor between coordination and execution [AGENTS.md:134-140](). The orchestrator tracks state in a persistent `AgentStore`, while the executor dispatches prompts to specific models.

| Component | Role | Code Entities / Tools |
|-----------|------|-----------------------|
| **Orchestrator** (Ruflo) | **LEDGER**: Tracks state, manages pools, and coordinates roles. | `swarm_init`, `agent_spawn`, `AgentStore` |
| **Executor** (Claude/Codex) | **WORKER**: Writes code, runs commands, implements logic. | `Codex`, `Claude Code`, `executeAgentTask` |

### Natural Language to Code Entity Mapping (Execution)

Title: Execution Flow Mapping
```mermaid
flowchart LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Spawn["'Spawn a Coder'"]
        Exec["'Execute Task'"]
        Learn["'Learn from Pattern'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        AS["AgentStore"]
        EAT["executeAgentTask"]
        MS["memory_search"]
        AEC["agent-execute-core.ts"]
        SK["Skills Library"]
    end

    Spawn --> AS
    Spawn --> SK
    Exec --> EAT
    Learn --> MS
    EAT --> AEC
    MS --> AEC
```

Sources: [AGENTS.md:102-108](), [v3/@claude-flow/codex/README.md:31-36](), [v3/@claude-flow/cli/agents/coder.yaml:1-7](), [.agents/skills/swarm-orchestration/SKILL.md:56-66]()

---

## Specialized Agent Types

Ruflo includes over 60 specialized agent types defined via YAML configurations (such as `coder.yaml`, `architect.yaml`, and `tester.yaml`) and enhanced by a library of reusable skills [.agents/skills/swarm-orchestration/SKILL.md:107-108](). These configurations specify capabilities and model-specific optimizations.

### Core Agent Profiles

| Agent Type | Primary Capabilities | Key Optimizations | Config File |
|------------|----------------------|-------------------|-------------|
| `coder` | `code-generation`, `refactoring`, `debugging` | `flash-attention`, `token-reduction` | [v3/@claude-flow/cli/agents/coder.yaml:1-11]() |
| `reviewer` | `code-review`, `quality-analysis`, `best-practices` | `incremental-analysis` | [v3/@claude-flow/cli/agents/reviewer.yaml:1-10]() |
| `architect` | `system-design`, `api-design`, `documentation` | `context-caching`, `memory-persistence` | [v3/@claude-flow/cli/agents/architect.yaml:1-11]() |
| `tester` | `unit-testing`, `integration-testing`, `coverage` | `parallel-execution` | [v3/@claude-flow/cli/agents/tester.yaml:1-10]() |
| `security-architect` | `threat-modeling`, `vulnerability-analysis` | `pattern-matching` | [v3/@claude-flow/cli/agents/security-architect.yaml:1-10]() |

For full documentation on configuration schemas, model tiers, and custom agent generation, see [Agent Types and Configuration](#6.1).

Sources: [v3/@claude-flow/cli/agents/coder.yaml:1-11](), [v3/@claude-flow/cli/agents/reviewer.yaml:1-10](), [v3/@claude-flow/cli/agents/architect.yaml:1-11](), [v3/@claude-flow/cli/agents/tester.yaml:1-10](), [v3/@claude-flow/cli/agents/security-architect.yaml:1-10]()

---

## Swarm Orchestration and Persistence

Agents are organized into swarms that maintain state and coordinate complex tasks across multiple files [.agents/skills/swarm-orchestration/SKILL.md:3-6](). 

- **Topologies**: Supports hierarchical, mesh, ring, and star architectures.
- **Consensus & Routing**: Utilizes structured message passing and memory routing to avoid task drift.

For details on initialization, consensus protocols, and the '1 MESSAGE = ALL PARALLEL' principle, see [Swarm Orchestration](#6.2).

### Natural Language to Code Entity Mapping (Coordination)

Title: Swarm Coordination Persistence Mapping
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        InitS["'Initialize Swarm'"]
        RouteT["'Route Task'"]
        StoreP["'Store Success Pattern'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        SI["swarm_init"]
        HR["hooks route"]
        MS["memory_store"]
        SST["SwarmStore"]
        HNSW["HNSW Index"]
    end

    InitS --> SI
    RouteT --> HR
    StoreP --> MS
    SI --> SST
    MS --> HNSW
```

Sources: [.agents/skills/swarm-orchestration/SKILL.md:30-55](), [.agents/skills/memory-management/SKILL.md:30-41](), [v3/@claude-flow/codex/README.md:88-93]()

---

## Hive-Mind and Dual-Mode Collaboration

Ruflo supports advanced execution patterns including a distributed hive-mind and dual-mode collaboration between Claude and Codex.

- **Hive-Mind**: Employs MCP tools and gate transport authentication for synchronized distributed runs. See [Hive-Mind and Workflows](#6.3).
- **Dual-Mode Collaboration**: Combines Claude (handling architecture and security) with Codex (handling implementation and optimization) via the `@claude-flow/codex` adapter. See [Dual-Mode Collaboration](#6.4).

Sources: [AGENTS.md:102-140](), [v3/@claude-flow/codex/README.md:17-28]()

---

