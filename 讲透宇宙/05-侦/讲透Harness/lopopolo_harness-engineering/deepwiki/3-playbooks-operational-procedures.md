<!-- source: DeepWiki mcp.deepwiki.com · repo lopopolo/harness-engineering · page 3 Playbooks: Operational Procedures · fetched 2026-11-13 -->

# Playbooks: Operational Procedures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [playbooks/AGENTS.md](playbooks/AGENTS.md)
- [playbooks/CLAUDE.md](playbooks/CLAUDE.md)
- [playbooks/README.md](playbooks/README.md)

</details>



Operational procedures in the Harness Engineering repository are codified as **Playbooks**. These documents are editorial syntheses that arrange the repository's core arguments and evidence into actionable scaffolds for humans and agents [playbooks/README.md:3-6]().

Playbooks serve as the bridge between the theoretical "Natural Language Space" of the [Core Theses: The Twelve Arguments](#2) and the practical "Code Entity Space" of an active engineering task. They are designed to be adapted or even rejected based on the specific constraints and authority of the target project [playbooks/AGENTS.md:10-11]().

## Playbook Selection Matrix

Choosing the correct playbook depends on the scope of the intervention and the desired outcome. The repository provides three primary operational paths:

| Objective | Playbook | Scope |
| :--- | :--- | :--- |
| **Improve** a specific agent task | [Improve One Harnessed Job](#3.1) | Single bounded job & its trajectory |
| **Audit** repository-wide boundaries | [Repository Review Playbook](#3.2) | Multiple journeys & ownership seams |
| **Measure** intervention success | [Evaluations: Measuring Harness Interventions](#4) | Comparative analysis over time |

Sources: [playbooks/README.md:8-16]()

## Operational Flow: From Thesis to Execution

The following diagram illustrates how the Playbooks interact with the repository's internal logic and external targets.

### Playbook Execution Model
```mermaid
graph TD
    subgraph "Natural Language Space (Harness Repository)"
        THESES["docs/*.md (Core Arguments)"]
        PB_DIR["playbooks/ (Procedures)"]
        SOURCES["sources/ (Evidence)"]
    end

    subgraph "Code Entity Space (Target Project)"
        JOB_CONTRACT["Job Contract / README.md"]
        TRAJECTORY["Work Trajectory (Logs/PRs)"]
        OWNERSHIP["Ownership Boundaries"]
    end

    THESES --> PB_DIR
    SOURCES --> PB_DIR
    
    PB_DIR -- "Applied to" --> JOB_CONTRACT
    PB_DIR -- "Inspects" --> TRAJECTORY
    PB_DIR -- "Validates" --> OWNERSHIP

    style PB_DIR stroke-width:4px
```
Sources: [playbooks/README.md:3-6](), [playbooks/AGENTS.md:8-13]()

## Summary of Playbooks

### 3.1 Improve One Harnessed Job
The `improve-harness.md` playbook focuses on the "Harness" around a single, representative job. It is used when an agent or human fails to complete a specific task effectively. The procedure involves recording a job contract, observing the baseline trajectory, and identifying the "earliest failed handoff" to state an intervention hypothesis.

For details, see [Improve One Harnessed Job](#3.1).

### 3.2 Repository Review Playbook
The `repository-review.md` playbook is a wider-lens audit. It inspects how work flows across the entire repository by reviewing ownership boundaries. This includes evaluating context delivery, capability legibility, and whether the repository effectively "teaches" the agent. It is used to identify systemic readiness blockers that prevent autonomous work.

For details, see [Repository Review Playbook](#3.2).

## Agent Guidelines for Playbooks

When an agent (such as Claude Code) executes these playbooks, specific operational constraints apply to ensure the integrity of the results:

*   **Distinction of Evidence:** Agents must keep observations, interpretations, and hypotheses distinct from the final verified outcomes [playbooks/AGENTS.md:12-13]().
*   **Subagent Usage:** For complex reviews, the main thread maintains responsibility for target authority and final claims, while subagents are used for bounded evidence gathering [playbooks/CLAUDE.md:7-9]().
*   **Non-Mutation:** Inspection authority granted by a playbook does not constitute permission to mutate the target repository unless explicitly authorized by the job contract [playbooks/AGENTS.md:14]().

### Agent Operation Logic
```mermaid
graph LR
    subgraph "Agent Internal Loop"
        MAIN["Main Thread (Authority)"]
        SUB["Subagent (Evidence)"]
    end

    subgraph "Playbook Procedure"
        STEP_1["Read Contract"]
        STEP_2["Gather Evidence"]
        STEP_3["Verify Outcome"]
    end

    MAIN --> STEP_1
    STEP_1 --> SUB
    SUB -- "Returns Findings" --> STEP_2
    STEP_2 --> MAIN
    MAIN --> STEP_3
```
Sources: [playbooks/CLAUDE.md:5-10](), [playbooks/AGENTS.md:8-14]()

---
Sources:
- [playbooks/README.md:1-23]()
- [playbooks/AGENTS.md:1-29]()
- [playbooks/CLAUDE.md:1-11]()

---

