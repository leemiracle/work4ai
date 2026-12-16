<!-- source: DeepWiki mcp.deepwiki.com · repo Shubhamsaboo/awesome-llm-apps · page 8 Agent Skills Framework · fetched 2026-11-19 -->

# Agent Skills Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent_skills/README.md](agent_skills/README.md)
- [agent_skills/advisor-orchestrator-worker/README.md](agent_skills/advisor-orchestrator-worker/README.md)
- [agent_skills/advisor-orchestrator-worker/SKILL.md](agent_skills/advisor-orchestrator-worker/SKILL.md)
- [agent_skills/advisor-orchestrator-worker/references/advisor-consult.md](agent_skills/advisor-orchestrator-worker/references/advisor-consult.md)
- [agent_skills/advisor-orchestrator-worker/references/fallbacks.md](agent_skills/advisor-orchestrator-worker/references/fallbacks.md)
- [agent_skills/advisor-orchestrator-worker/references/worker-brief.md](agent_skills/advisor-orchestrator-worker/references/worker-brief.md)
- [agent_skills/dependency-doctor/README.md](agent_skills/dependency-doctor/README.md)
- [agent_skills/dependency-doctor/SKILL.md](agent_skills/dependency-doctor/SKILL.md)
- [agent_skills/dependency-doctor/references/dependency-pitfalls.md](agent_skills/dependency-doctor/references/dependency-pitfalls.md)
- [agent_skills/dependency-doctor/scripts/dep_doctor.py](agent_skills/dependency-doctor/scripts/dep_doctor.py)
- [agent_skills/evals/advisor-orchestrator-worker/evals.json](agent_skills/evals/advisor-orchestrator-worker/evals.json)
- [agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json](agent_skills/evals/advisor-orchestrator-worker/trigger-cases.json)
- [agent_skills/evals/dependency-doctor/evals.json](agent_skills/evals/dependency-doctor/evals.json)
- [agent_skills/evals/dependency-doctor/test_dep_doctor.py](agent_skills/evals/dependency-doctor/test_dep_doctor.py)
- [agent_skills/evals/dependency-doctor/trigger-cases.json](agent_skills/evals/dependency-doctor/trigger-cases.json)
- [agent_skills/project-graveyard/README.md](agent_skills/project-graveyard/README.md)
- [agent_skills/project-graveyard/scripts/graveyard.py](agent_skills/project-graveyard/scripts/graveyard.py)

</details>



The **Agent Skills Framework** provides a modular system for extending LLM-based coding agents (such as Claude Code, Codex, and Cursor) with deterministic, drop-in tools. Unlike simple prompt-based instructions, these skills combine specialized agent reasoning with local scripts and researched references to perform verifiable, high-precision tasks [agent_skills/README.md:1-15]().

## Modular Architecture

A skill is defined as a self-contained directory containing a `SKILL.md` manifest, which specifies the agent's instructions, execution logic, and tool requirements [agent_skills/README.md:5-6]().

### Core Components
*   **SKILL.md**: The entry point for agent discovery. It defines when the skill should be triggered and the logic for using its associated scripts [agent_skills/advisor-orchestrator-worker/SKILL.md:1-20]().
*   **Deterministic Scripts**: Local code (often Python or Bash) that performs the heavy lifting, ensuring work is grounded in reality rather than model hallucinations [agent_skills/README.md:11-13]().
*   **Evaluation Harnesses**: Every skill includes an executable evaluation in the `evals/` directory to verify performance against real inputs before deployment [agent_skills/README.md:57-58]().

### Natural Language to Code Entity Mapping

The following diagram illustrates how natural language intent from a user is mapped to specific code entities within the framework.

**Intent to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        "User Request" -->|"Trigger Detection"| "Intent Pattern"
    end

    subgraph "Code Entity Space"
        "Intent Pattern" -->|"Loads"| SKILL_MD["SKILL.md (Manifest)"]
        SKILL_MD -->|"Executes"| SCRIPTS["Local Scripts (e.g., dep_doctor.py, graveyard.py)"]
        SKILL_MD -->|"Consults"| REFS["References (e.g., dependency-pitfalls.md)"]
        SCRIPTS -->|"Validates"| EVALS["Evals (e.g., test_graveyard.py)"]
    end

    style SKILL_MD stroke-dasharray: 5 5
```
Sources: [agent_skills/README.md:5-15](), [agent_skills/dependency-doctor/SKILL.md:1-18](), [agent_skills/project-graveyard/README.md:65-73]()

---

## 8.1 Core Skills: Dependency Doctor and Project Graveyard

These skills focus on forensic analysis of local environments and project history.

*   **Dependency Doctor**: Audits manifests (`requirements.txt`, `pyproject.toml`, `package.json`) for "footguns" like standard-library shadowing, obsolete backports, and unpinned dependencies [agent_skills/dependency-doctor/SKILL.md:4-11](). It uses a deterministic engine in `dep_doctor.py` [agent_skills/dependency-doctor/scripts/dep_doctor.py:1-7]().
*   **Project Graveyard**: Scans local directories for abandoned git repositories to diagnose "cause of death" (e.g., "deploy fear" or "shiny object syndrome") [agent_skills/project-graveyard/README.md:7-13](). It identifies projects with a "pulse" that are candidates for resurrection [agent_skills/project-graveyard/scripts/graveyard.py:5-12]().

For details, see [Core Skills: Dependency Doctor and Project Graveyard](#8.1).

**Sources:** [agent_skills/dependency-doctor/README.md:1-7](), [agent_skills/project-graveyard/README.md:1-15]()

---

## 8.2 Advisor-Orchestrator-Worker and Scope Creep Detector

This tier focuses on multi-model coordination and project management.

*   **Advisor-Orchestrator-Worker**: Orchestrates a three-tier team. An **Orchestrator** (the primary agent) splits tasks into stateless briefs for cheap **Workers** (e.g., Gemini 3.5 Flash) and consults an expensive **Advisor** (e.g., Claude Fable 5) for strategy and taste passes [agent_skills/advisor-orchestrator-worker/README.md:1-15]().
*   **Scope Creep Detector**: Analyzes diffs against stated intent to flag unrelated file changes and recommend splits [agent_skills/README.md:25]().
*   **Commit Archaeologist**: Reconstructs the intent behind specific code regions by analyzing local git history [agent_skills/README.md:22]().

**Model Team Orchestration Logic**
```mermaid
sequenceDiagram
    participant O as "Orchestrator (SKILL.md)"
    participant A as "Advisor (Claude CLI/API)"
    participant W as "Workers (agy CLI/API)"

    O->>A: "Consult: Review Plan (advisor-consult.md)"
    A-->>O: "Strategy Critique"
    O->>W: "Dispatch: Parallel Subtasks (worker-brief.md)"
    W-->>O: "Stateless Results"
    O->>O: "Verify & Synthesize"
    O->>A: "Consult: Taste Pass"
    A-->>O: "Final Risks/Approval"
```
Sources: [agent_skills/advisor-orchestrator-worker/SKILL.md:81-115](), [agent_skills/advisor-orchestrator-worker/README.md:11-15]()

For details, see [Advisor-Orchestrator-Worker and Scope Creep Detector](#8.2).

---

## 8.3 Thinking Out Loud and Self-Improving Agent Skills

These skills enhance the transparency and evolution of the agent itself.

*   **Thinking Out Loud**: Provides a scannable brief of what the agent "heard" before it acts, particularly useful for voice-based interactions where guesses are quarantined and reversals flagged [agent_skills/README.md:27]().
*   **Self-Improving Agent Skills**: A meta-skill that uses the Google Agent Development Kit (ADK) and Gemini to automatically optimize other agent skills based on performance data [agent_skills/README.md:26]().

For details, see [Thinking Out Loud and Self-Improving Agent Skills](#8.3).

**Sources:** [agent_skills/README.md:26-28]()

---

## Installation and Compatibility

Skills are compatible with any agent supporting the `SKILL.md` format. They can be installed via the `skills` CLI [agent_skills/README.md:31-38]():

```bash
npx skills add https://github.com/Shubhamsaboo/awesome-llm-apps/tree/main/agent_skills/<skill-name>
```

| Agent | Default Skills Directory |
| :--- | :--- |
| **Claude Code** | `~/.claude/skills/` |
| **Codex** | `~/.codex/skills/` |
| **Cursor** | `~/.cursor/skills/` |
| **Antigravity** | `.agents/skills/` (Project-local) |

**Sources:** [agent_skills/README.md:41-51]()

---

