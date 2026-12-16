<!-- source: DeepWiki mcp.deepwiki.com · repo QoderAI/better-harness · page 7 Agent Skills System · fetched 2026-11-13 -->

# Agent Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/2026-07-30-manual-direct-fix-routing.md](docs/specs/2026-07-30-manual-direct-fix-routing.md)
- [docs/specs/2026-08-03-asset-route-selection-freshness.md](docs/specs/2026-08-03-asset-route-selection-freshness.md)
- [references/agent-customize/agents-md-review.md](references/agent-customize/agents-md-review.md)
- [references/agent-customize/skill-discovery.md](references/agent-customize/skill-discovery.md)
- [references/project-harness/design-md-contract.md](references/project-harness/design-md-contract.md)
- [skills/better-harness/SKILL.md](skills/better-harness/SKILL.md)
- [skills/better-harness/references/manual-direct-fix.md](skills/better-harness/references/manual-direct-fix.md)

</details>



The **Agent Skills System** is a two-tier architecture designed to provide AI agents with reusable, verifiable, and portable operational capabilities. By separating canonical skill logic from host-specific implementations, the system ensures that complex workflows (like traceability reviews or harness creation) remain consistent across different agent platforms (Claude Code, Codex, Qoder, Cursor, etc.).

## Two-Tier Skill Architecture

The system distinguishes between shared, portable logic and local, host-specific wrappers.

| Tier | Directory | Purpose | Ownership |
| :--- | :--- | :--- | :--- |
| **Canonical** | `skills/` | Shared workflows, reusable harness jobs, and platform-agnostic logic. | Primary source of truth. |
| **Host-Local** | `.agents/skills/` | Repo-local host skills, host-specific wrappers, and generated mirrors. | Secondary; usually points to `skills/`. |

Local skills in `.agents/skills/` are often used for host-only logic or as wrappers that point back to their canonical root `skills/` owner.

### The `SKILL.md` Contract
Every skill directory, whether canonical or local, uses `SKILL.md` as its entrypoint [skills/better-harness/SKILL.md:1-4](). This file acts as a router and execution contract with the following structure:
*   **Frontmatter**: Contains the skill `name` and a `description` which serves as the trigger condition for the agent [skills/better-harness/SKILL.md:2-3]().
*   **Execution Steps**: A numbered sequence of operations (e.g., Step 1: Resolve Scope, Step 2: Evidence Passes) [skills/better-harness/SKILL.md:11-126]().
*   **Routing Logic**: Directs the agent to specific sub-protocols based on user intent (e.g., Manual Direct Fix vs. Finding-bound Fix) [skills/better-harness/SKILL.md:13-16]().

### Skill Discovery & Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Slash Command"]
        Intent["Intent: /better-harness fix ..."]
    end

    subgraph "Code Entity Space"
        Discovery["references/agent-customize/skill-discovery.md"]
        RootSkill["skills/better-harness/SKILL.md"]
        RefFile["skills/better-harness/references/manual-direct-fix.md"]
        CLI["scripts/better-harness.mjs"]
    end

    UserPrompt --> Discovery
    Discovery --> RootSkill
    RootSkill -- "Routes to" --> RefFile
    RootSkill -- "Invokes" --> CLI
```
**Sources:** [skills/better-harness/SKILL.md:11-20](), [references/agent-customize/skill-discovery.md:1-12](), [docs/specs/2026-07-30-manual-direct-fix-routing.md:61-67]().

---

## Harness Skill Creator (Meta-Skill)

The `harness-skill-creator` is a specialized meta-skill used to bootstrap new skills from existing workflows or evidence. It enforces a "minimum skill shape" to prevent bloat.

### Minimum Skill Shape
A valid new skill must include:
1.  **SKILL.md**: The execution contract and frontmatter.
2.  **References**: Human-readable guidance files (e.g., `references/agent-customize/skill-discovery.md`).
3.  **Validation Gates**: Deterministic checks like `quick_validate.py` or `qodercli` gates.

### The Forward-Test Loop
New skills are validated through a "Forward-Test Loop." This process tests the skill's prompt contract to ensure it doesn't rely on source-specific assumptions and correctly handles inputs like the Evidence Bundle [skills/better-harness/SKILL.md:34-39]().

For details, see [harness-skill-creator Meta-Skill](#7.2).

**Sources:** [skills/better-harness/SKILL.md:11-53](), [references/agent-customize/skill-discovery.md:28-44]().

---

## Execution & Routing Mechanisms

The skills system uses sophisticated routing to handle different task types within a single skill surface.

### Manual Direct Fix vs. Finding-bound Fix
The `better-harness` skill distinguishes between machine-led repairs and manual user requests:
*   **Finding-bound Fix**: Triggered by a `<better-harness-fix-output>` callback, targeting a specific finding ID [skills/better-harness/SKILL.md:14-14]().
*   **Manual Direct Fix**: Triggered by explicit leading keywords like `fix` or `repair` without a callback [skills/better-harness/SKILL.md:15-15](). It is task-local and avoids the full evidence bundle overhead [skills/better-harness/references/manual-direct-fix.md:1-9]().

### Evidence-Based Validation
Skills leverage the core harness CLI to gather evidence before making recommendations. For example, the `better-harness` skill runs three independent evidence passes (Session, Project, and Agent Customize) to ensure isolation and specialist focus [skills/better-harness/SKILL.md:69-105]().

```mermaid
graph LR
    subgraph "Evidence Pipeline"
        EB["harness evidence-bundle"]
        S1["Agent 1: Session Evidence"]
        S2["Agent 2: Project Harness"]
        S3["Agent 3: Agent Customize"]
    end

    EB -- "Parallel Delegation" --> S1
    EB -- "Parallel Delegation" --> S2
    EB -- "Parallel Delegation" --> S3
    
    S1 -- "Facts" --> Lead["Lead Reconciliation"]
    S2 -- "Findings" --> Lead
    S3 -- "Inventory" --> Lead
```
**Sources:** [skills/better-harness/SKILL.md:70-120](), [docs/specs/2026-08-03-asset-route-selection-freshness.md:10-19]().

---

## Primary Skills

The system includes several high-level skills that orchestrate complex agent behaviors:

### change-traceability-review
A specialized skill for auditing the relationship between requirements (specs) and implementation (commits). It operates in three modes: Spec Preparation, Review Readiness, and Review Retrospective.
For details, see [change-traceability-review Skill](#7.1).

### skill-review & triangulate-spec-review
The `skill-review` skill manages the audit protocol for agent skills [references/agent-customize/skill-discovery.md:9-11](), while `triangulate-spec-review` utilizes a "triad" of agents to reconcile different perspectives on a specification.
For details, see [skill-review & triangulate-spec-review Skills](#7.3).

**Sources:** [skills/better-harness/SKILL.md:1-6](), [references/agent-customize/skill-discovery.md:1-26](), [docs/specs/2026-07-30-manual-direct-fix-routing.md:1-15]().

---

