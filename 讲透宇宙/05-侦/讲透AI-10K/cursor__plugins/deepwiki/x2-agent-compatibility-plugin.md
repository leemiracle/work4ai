<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Agent Compatibility Plugin · fetched 2026-11-19 -->

# Agent Compatibility Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agent-compatibility/.cursor-plugin/plugin.json](agent-compatibility/.cursor-plugin/plugin.json)
- [agent-compatibility/CHANGELOG.md](agent-compatibility/CHANGELOG.md)
- [agent-compatibility/LICENSE](agent-compatibility/LICENSE)
- [agent-compatibility/README.md](agent-compatibility/README.md)
- [agent-compatibility/agents/compatibility-scan-review.md](agent-compatibility/agents/compatibility-scan-review.md)
- [agent-compatibility/agents/docs-reliability-review.md](agent-compatibility/agents/docs-reliability-review.md)
- [agent-compatibility/agents/startup-review.md](agent-compatibility/agents/startup-review.md)
- [agent-compatibility/agents/validation-review.md](agent-compatibility/agents/validation-review.md)
- [agent-compatibility/skills/check-agent-compatibility/SKILL.md](agent-compatibility/skills/check-agent-compatibility/SKILL.md)

</details>



The **Agent Compatibility Plugin** is a specialized diagnostic toolset designed to evaluate how effectively an AI agent can operate within a given codebase. It combines a deterministic CLI scanner with focused agentic reviews to audit the repository's cold-start viability, the reliability of its documentation, and the efficiency of its local development loops.

The plugin identifies friction points that specifically hinder autonomous agents, such as ambiguous setup paths, missing prerequisites, or overly heavy validation cycles [agent-compatibility/README.md:1-5]().

## Core Architecture

The plugin architecture follows a Fan-Out/Synthesize pattern. A central skill coordinates multiple specialized subagents, each focusing on a specific domain of repository compatibility.

### System Overview Diagram
The following diagram illustrates the relationship between the central skill, the subagents, and the external CLI tool, bridging Natural Language Space to Code Entity Space.

"Agent Compatibility System Architecture"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        User["User Prompt"]
        Skill["check-agent-compatibility SKILL.md"]
    end

    subgraph "Code_Entity_Space"
        CLI["agent-compatibility CLI (npm)"]
        
        subgraph "Review_Agents"
            ASR["startup-review.md"]
            AVR["validation-review.md"]
            ADR["docs-reliability-review.md"]
            ACS["compatibility-scan-review.md"]
        end
    end

    User --> Skill
    Skill --> ACS
    Skill --> ASR
    Skill --> AVR
    Skill --> ADR

    ACS -- "npx -y agent-compatibility" --> CLI
    ASR -- "Reads README/scripts" --> FS["File System"]
    AVR -- "Inspects test/lint paths" --> FS
    ADR -- "Follows setup path" --> FS

    ACS -.-> Skill
    ASR -.-> Skill
    AVR -.-> Skill
    ADR -.-> Skill
```
Sources: [agent-compatibility/README.md:7-13](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:12-17]()

## The check-agent-compatibility Skill

The `check-agent-compatibility` skill serves as the primary entry point. It orchestrates a full pass by launching four sub-tasks in parallel, ensuring that different evaluation concerns do not bleed into one another [agent-compatibility/skills/check-agent-compatibility/SKILL.md:12-18]().

### Workflow Implementation
1. **Orchestration**: It invokes `compatibility-scan-review`, `startup-review`, `validation-review`, and `docs-reliability-review` [agent-compatibility/skills/check-agent-compatibility/SKILL.md:14-17]().
2. **Scoring Logic**: It calculates a blended score based on both deterministic data and behavioral observations [agent-compatibility/skills/check-agent-compatibility/SKILL.md:23-24]().
3. **Synthesis**: It generates a compact markdown report featuring a single score and a prioritized list of top fixes [agent-compatibility/skills/check-agent-compatibility/SKILL.md:29-36]().

Sources: [agent-compatibility/skills/check-agent-compatibility/SKILL.md:1-46]()

## Specialized Review Agents

The plugin employs four distinct agents, each defined as a `.md` agent file in the `agents/` directory. All agents are configured with `readonly: true` and use the `fast` model profile [agent-compatibility/agents/startup-review.md:4-5](), [agent-compatibility/agents/validation-review.md:4-5]().

| Agent | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `compatibility-scan-review` | CLI Wrapper | Runs `npx -y agent-compatibility@latest` to get a raw heuristic score [agent-compatibility/agents/compatibility-scan-review.md:18](). |
| `startup-review` | Cold-start Audit | Attempts to bootstrap the repo within a time budget and reports failure points [agent-compatibility/agents/startup-review.md:19-24](). |
| `validation-review` | Loop Efficiency | Evaluates if an agent can verify a small change (tests/lint) without a full-repo run [agent-compatibility/agents/validation-review.md:18-22](). |
| `docs-reliability-review` | Documentation Drift | Follows documented setup paths literally to find where docs deviate from reality [agent-compatibility/agents/docs-reliability-review.md:18-21](). |

Sources: [agent-compatibility/agents/compatibility-scan-review.md:1-6](), [agent-compatibility/agents/startup-review.md:1-6](), [agent-compatibility/agents/validation-review.md:1-6](), [agent-compatibility/agents/docs-reliability-review.md:1-6]()

## Scoring Model

The plugin uses a blended scoring model to provide a single Agent Compatibility Score.

### Blended Formula
The final score is a weighted average of the deterministic scanner results and the combined workflow observations:

```text
Agent Compatibility Score = round((deterministic * 0.7) + (workflow * 0.3))
```
[agent-compatibility/README.md:26-27](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:23-24]()

### Component Weights
The `workflow_score` itself is a rounded average of three specific behavioral checks [agent-compatibility/skills/check-agent-compatibility/SKILL.md:19-22]():
* **Startup Compatibility Score**: Measures guesswork required to boot [agent-compatibility/README.md:19]().
* **Validation Loop Score**: Measures practicality of verifying changes [agent-compatibility/README.md:20]().
* **Docs Reliability Score**: Measures match between docs and setup path [agent-compatibility/README.md:21]().

### Scoring Anchors
Agents are instructed to avoid round buckets and instead use specific anchors [agent-compatibility/agents/startup-review.md:25-31]():
* **~93/100**: Works within budget; standard prerequisites only.
* **~84/100**: Works after recovery steps or digging.
* **~68/100**: Manual/ambiguous; too expensive for normal agent use.
* **~27/100**: No credible path found.
* **~12/100**: Blocked on external secrets/infra.

Sources: [agent-compatibility/README.md:15-30](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:19-27](), [agent-compatibility/agents/startup-review.md:25-31]()

## CLI Usage Patterns

The plugin relies on the `agent-compatibility` npm package. It does not bundle the scanner code directly but executes it via `npx` [agent-compatibility/README.md:45-47]().

### Common Commands
The following patterns are used by the `compatibility-scan-review` agent to interact with the CLI:

| Pattern | Description |
| :--- | :--- |
| `npx -y agent-compatibility@latest .` | Default scan with compact terminal dashboard [agent-compatibility/README.md:52](). |
| `npx -y agent-compatibility@latest --json .` | Structured output for agent reasoning [agent-compatibility/README.md:58](). |
| `npx -y agent-compatibility@latest --md .` | Markdown output for direct user reporting [agent-compatibility/README.md:64](). |
| `npx -y agent-compatibility@latest . --config <path>` | Override ignored paths or scoring weights [agent-compatibility/README.md:76](). |

Sources: [agent-compatibility/README.md:45-78](), [agent-compatibility/agents/compatibility-scan-review.md:18]()

## Data Flow and Entities

The following diagram maps high-level plugin concepts to the specific manifest definitions and code files defined in the repository.

"Entity Mapping: Plugin Concepts to Code"
```mermaid
graph LR
    subgraph "Plugin_Manifest"
        Manifest["agent-compatibility/.cursor-plugin/plugin.json"]
    end

    subgraph "Skills_Implementation"
        CheckSkill["agent-compatibility/skills/check-agent-compatibility/SKILL.md"]
    end

    subgraph "Agents_Prompts_Logic"
        StartAgent["agent-compatibility/agents/startup-review.md"]
        ValidAgent["agent-compatibility/agents/validation-review.md"]
        DocAgent["agent-compatibility/agents/docs-reliability-review.md"]
        ScanAgent["agent-compatibility/agents/compatibility-scan-review.md"]
    end

    Manifest -- "defines skills" --> CheckSkill
    Manifest -- "defines agents" --> StartAgent
    Manifest -- "defines agents" --> ValidAgent
    Manifest -- "defines agents" --> DocAgent
    Manifest -- "defines agents" --> ScanAgent

    CheckSkill -- "Orchestrates" --> ScanAgent
    CheckSkill -- "Orchestrates" --> StartAgent
    CheckSkill -- "Orchestrates" --> ValidAgent
    CheckSkill -- "Orchestrates" --> DocAgent
```
Sources: [agent-compatibility/.cursor-plugin/plugin.json:30-31](), [agent-compatibility/skills/check-agent-compatibility/SKILL.md:14-17]()

---

