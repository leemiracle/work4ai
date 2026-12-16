<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 2 Agent System — Subagent Definitions and Orchestration · fetched 2026-11-16 -->

# Agent System — Subagent Definitions and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)
- [agents/architect.toml](agents/architect.toml)
- [agents/bloodhound-analyst.toml](agents/bloodhound-analyst.toml)
- [agents/code-reviewer.toml](agents/code-reviewer.toml)
- [agents/domain-ops.toml](agents/domain-ops.toml)
- [agents/internal-network-recon.toml](agents/internal-network-recon.toml)
- [agents/ludus.toml](agents/ludus.toml)
- [agents/mythic-developer.toml](agents/mythic-developer.toml)
- [agents/osint-recon.toml](agents/osint-recon.toml)
- [agents/planner.toml](agents/planner.toml)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



## Purpose and Scope

The `agents/` directory in the SpecterOps skills repository houses 21 specialized TOML-based agent definitions. These agent profiles act as discrete, domain-expert subagents for AI assistants like Codex and Claude Code. Each agent configuration defines a precise mission, bounded responsibilities, underlying model parameters (such as reasoning effort), sandbox isolation modes, bound skill families, and explicit coordination routing rules. 

This page provides a high-level architectural overview of the agent system and how subagents coordinate their workflows. For granular details on specific agent categories, see the child pages:
- Planning and Architecture Agents: [Planning and Architecture Agents](#2.1)
- Security Operations Agents: [Security Operations Agents](#2.2)
- Development and QA Agents: [Development and QA Agents](#2.3)

Sources: [agents/architect.toml:1-34](), [agents/planner.toml:1-34]()

---

## Agent TOML Structure and Configuration

Every agent in the repository is defined via a structured TOML manifest. These manifests govern how the AI assistant interprets its runtime context, what file system privileges it holds, and which specialized skill instructions it can invoke.

Key structural properties common across all agent configurations include:
- **`name`**: The unique identifier of the subagent (e.g., `architect`, `planner`, `domain-ops`).
- **`description`**: A concise natural language summary used by orchestrators to select the correct subagent.
- **`model`** and **`model_reasoning_effort`**: Performance tuning parameters (e.g., `gpt-5.4` with `high` reasoning effort for complex analytical tasks) [agents/architect.toml:3-4]().
- **`sandbox_mode`**: Security isolation bounds, specified as either `read-only` or `workspace-write` [agents/architect.toml:5](), [agents/osint-recon.toml:5]().
- **`developer_instructions`**: System prompts outlining the subagent's mission, primary repo skills, standard workflows, and strict coordination/routing boundaries [agents/architect.toml:7-34]().

Sources: [agents/architect.toml:1-34](), [agents/osint-recon.toml:1-5]()

---

## Orchestration and Coordination Routing

The agent ecosystem relies on explicit routing directives embedded within each TOML file. Rather than relying on a monolithic agent to handle multi-disciplinary tasks, the system enforces a federated model where broad objectives are broken down by orchestrators (`planner` [agents/planner.toml:1-34](), `architect` [agents/architect.toml:1-34]()) and delegated to domain specialists (`bloodhound-analyst` [agents/bloodhound-analyst.toml:1-37](), `domain-ops` [agents/domain-ops.toml:1-36](), `osint-recon` [agents/osint-recon.toml:1-33](), etc.).

```mermaid
graph TD
    User["User Objective"] --> Planner["agents/planner.toml"]
    Planner -->|Decompose & Route| Arch["agents/architect.toml"]
    Planner -->|Graph Analysis| BH["agents/bloodhound-analyst.toml"]
    Planner -->|Identity Ops| Dom["agents/domain-ops.toml"]
    BH -->|Graph Context| Dom
    Dom -->|Findings| Report["Report Delivery"]
    
    subgraph "Natural Language Space"
        User
    end
    
    subgraph "Code Entity Space"
        Planner
        Arch
        BH
        Dom
    end
```
*Figure 1: Natural Language Space to Code Entity Space — Agent Routing Topology*

Sources: [agents/planner.toml:1-34](), [agents/architect.toml:1-34](), [agents/bloodhound-analyst.toml:1-37](), [agents/domain-ops.toml:1-36]()

### Delegation Lifecycle

When an operator provides a high-level task, the lifecycle follows a strict handoff protocol governed by the coordination clauses in each agent's developer instructions:

```mermaid
sequenceDiagram
    participant User as "User"
    participant Planner as "agents/planner.toml"
    participant Specialist as "Domain Specialist Agent"
    participant Reporter as "Report Writer"

    User->>Planner: "Initiate assessment or engineering task"
    Planner->>Planner: "Decompose into bounded tasks and select agent"
    Planner->>Specialist: "Delegate task with scoped parameters & skills"
    Specialist->>Specialist: "Execute bounded workflow & gather evidence"
    Specialist->>Reporter: "Hand off validated findings / code changes"
    Reporter->>User: "Synthesized deliverable"
```
*Figure 2: Natural Language Space to Code Entity Space — Agent Subagent Delegation Lifecycle*

Sources: [agents/planner.toml:7-34](), [agents/architect.toml:29-34]()

---

## Agent Categories

The 21 agents are partitioned into three core functional categories. For deep-dive specifications on each group, refer to their respective child pages:

1. **Planning and Architecture Agents**: Focused on high-level orchestration, repository design, research synthesis, and reporting deliverables. For details, see [Planning and Architecture Agents](#2.1).
2. **Security Operations Agents**: Specialized in offensive tradecraft, reconnaissance, Active Directory validation, C2 operations, and network enumeration. For details, see [Security Operations Agents](#2.2).
3. **Development and QA Agents**: Dedicated to source code review, binary analysis, cyber range provisioning, telemetry analysis, and vulnerability research. For details, see [Development and QA Agents](#2.3).

Sources: [agents/architect.toml:1-34](), [agents/domain-ops.toml:1-36](), [agents/ludus.toml:1-30]()

---

