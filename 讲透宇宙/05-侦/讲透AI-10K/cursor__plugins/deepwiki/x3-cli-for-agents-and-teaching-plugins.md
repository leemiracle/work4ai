<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page CLI for Agents and Teaching Plugins · fetched 2026-11-19 -->

# CLI for Agents and Teaching Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli-for-agent/.cursor-plugin/plugin.json](cli-for-agent/.cursor-plugin/plugin.json)
- [grok-voice/.cursor-plugin/plugin.json](grok-voice/.cursor-plugin/plugin.json)
- [grok-voice/LICENSE](grok-voice/LICENSE)
- [grok-voice/README.md](grok-voice/README.md)
- [grok-voice/assets/logo.png](grok-voice/assets/logo.png)
- [grok-voice/assets/logo.svg](grok-voice/assets/logo.svg)
- [grok-voice/skills/add-dictation/SKILL.md](grok-voice/skills/add-dictation/SKILL.md)
- [grok-voice/skills/add-read-aloud/SKILL.md](grok-voice/skills/add-read-aloud/SKILL.md)
- [grok-voice/skills/add-voice/SKILL.md](grok-voice/skills/add-voice/SKILL.md)

</details>



This page documents two specialized utility plugins: `cli-for-agent`, which provides architectural patterns for designing command-line interfaces optimized for autonomous coding agents [cli-for-agent/.cursor-plugin/plugin.json:1-29](), and `teaching`, which facilitates structured skill acquisition, roadmap creation, and learning retrospectives.

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

## 1. CLI for Agent Plugin (`cli-for-agent`)

The `cli-for-agent` plugin is a developer-tooling plugin designed to resolve friction between human-centric CLI UX design and the operational constraints of autonomous coding agents [cli-for-agent/.cursor-plugin/plugin.json:1-29](). It defines explicit design patterns that ensure CLIs are non-blocking, deterministic, and reliable for automated execution pipelines [cli-for-agent/.cursor-plugin/plugin.json:1-29]().

### 1.1 Core Design Patterns
The plugin enforces several key patterns to prevent agents from getting blocked by interactive prompts, missing context, or destructive side effects [cli-for-agent/.cursor-plugin/plugin.json:1-29]().

| Pattern | Description | Code Requirement |
|:---|:---|:---|
| **Non-interactive First** | Every input must be expressible via flags to avoid arrow-key menus or blocking terminal prompts [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Use flags for all inputs; fallback to interactive only if flags are missing [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Layered Help** | Avoid dumping full monolithic manuals. Subcommands should own their contextual documentation [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Implement `--help` per subcommand with copy-pasteable execution examples [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Idempotency** | Successful commands run twice should result in a clean no-op or explicit "already done" state [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Prevent duplicate side effects on agent retries [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Safety Gates** | Destructive actions require explicit bypass flags for headless automation [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Provide `--dry-run` for planning phases and `--yes`/`--force` for execution [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |
| **Structured Output** | Success should return machine-parsable data (JSON IDs, resource URLs) rather than purely decorative text [cli-for-agent/.cursor-plugin/plugin.json:1-29](). | Return plain text identifiers or structured summaries [cli-for-agent/.cursor-plugin/plugin.json:1-29](). |

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

### 1.2 Agent Discovery Workflow
The following diagram illustrates how an agent interacts with a CLI designed according to the `cli-for-agent` skill patterns, bridging natural language task goals to concrete command-line entities.

**Agent-CLI Interaction Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentTask: 'Deploy to Staging'"]
    end

    subgraph "CodeEntitySpace"
        B["PluginManifest: plugin.json"]
        C["Pattern: Non-interactive First"]
        D["Pattern: Layered Help"]
        E["Pattern: Actionable Errors"]
    end

    A --> B
    B -->|"Step1: Discover"| D
    D -->|"Execution"| F["mycli deploy --help"]
    F -->|"Step2: Execute"| C
    C -->|"Execution"| G["mycli deploy --env staging"]
    G -->|"Error Encountered"| E
    E -->|"Actionable Output"| H["Error: Missing --tag. Example: mycli deploy --tag v1"]
```
Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

---

## 2. Teaching Plugin (`teaching`)

The `teaching` plugin is a utility plugin providing workflows for skill mapping, personalized practice plans, and iterative feedback loops. It is designed to assist engineers in acquiring complex technical competencies across multiple sessions.

### 2.1 Skill: `create-learning-path`
This skill builds a personalized roadmap by sequencing topics from fundamentals to applied production practice.

*   **Workflow**: Assesses baseline knowledge, defines concrete milestone projects, and establishes deliberate practice exercises.
*   **Guardrails**: Ensures milestones are realistically achievable and prioritizes a focused set of materials to prevent cognitive overload.
*   **Outputs**: Milestone-based plans, practice assignments, and progress verification rubrics.

### 2.2 Skill: `run-learning-retrospective`
This skill evaluates progress and identifies technical blockers to dynamically adjust the learning plan.

*   **Workflow**: Reviews completed work against target outcomes, identifies weak concepts, and adjusts pacing or upcoming tasks.
*   **Outputs**: Progress retrospective, updated learning plans, and next milestone definitions.

### 2.3 Teaching Data Flow
The teaching plugin maps natural language learning goals into structured learning paths and retrospective evaluations.

**Learning Path Lifecycle**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Goal["UserGoal: 'Learn Rust'"]
        Feedback["UserFeedback: 'Struggling with Borrow Checker'"]
    end

    subgraph "CodeEntitySpace"
        CLP["Skill: create-learning-path"]
        RLR["Skill: run-learning-retrospective"]
        Plan["Output: learning-plan.md"]
    end

    Goal --> CLP
    CLP --> Plan
    Plan --> Feedback
    Feedback --> RLR
    RLR -->|"Adjusts"| Plan
```
Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

### 2.4 Plugin Components Summary
| Component | Type | Path |
|:---|:---|:---|
| `create-learning-path` | Skill | `teaching/skills/create-learning-path/SKILL.md` |
| `run-learning-retrospective` | Skill | `teaching/skills/run-learning-retrospective/SKILL.md` |
| `avatar.png` | Asset | `teaching/assets/avatar.png` |

Sources: [cli-for-agent/.cursor-plugin/plugin.json:1-29]()

---

