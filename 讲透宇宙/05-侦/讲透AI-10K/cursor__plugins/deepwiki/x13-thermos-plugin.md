<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · extra page Thermos Plugin · fetched 2026-11-19 -->

# Thermos Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [thermos/.cursor-plugin/plugin.json](thermos/.cursor-plugin/plugin.json)
- [thermos/CHANGELOG.md](thermos/CHANGELOG.md)
- [thermos/LICENSE](thermos/LICENSE)
- [thermos/README.md](thermos/README.md)
- [thermos/agents/thermo-nuclear-code-quality-review-subagent.md](thermos/agents/thermo-nuclear-code-quality-review-subagent.md)
- [thermos/agents/thermo-nuclear-review-subagent.md](thermos/agents/thermo-nuclear-review-subagent.md)
- [thermos/assets/logo.png](thermos/assets/logo.png)
- [thermos/skills/thermo-nuclear-code-quality-review/SKILL.md](thermos/skills/thermo-nuclear-code-quality-review/SKILL.md)
- [thermos/skills/thermo-nuclear-review/SKILL.md](thermos/skills/thermo-nuclear-review/SKILL.md)

</details>



The Thermos plugin provides "thermo-nuclear" branch review capabilities for Cursor agents, focusing on deep correctness, security audits, and aggressive maintainability rubrics [thermos/README.md:1-3](). It implements a parallel orchestration pattern where specialized subagents evaluate different aspects of a codebase simultaneously to provide a comprehensive audit [thermos/README.md:41-45]().

## Architecture and Component Model

The plugin is structured into three layers: an orchestrator skill, specialized subagents, and specific review rubrics defined as skills [thermos/README.md:13-37](). It is defined via its manifest file `[thermos/.cursor-plugin/plugin.json:1-32]`, exposing skills from `[thermos/skills/]()` and agents from `[thermos/agents/]()`.

### Natural Language to Code Entity Mapping
The following diagram illustrates how natural language review requests bridge into concrete code entities within the plugin repository.

**Natural Language to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        REQ[""Run a thermos review""]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        SK_TH[""skill: thermos""]
        AG_SNR[""agent: thermo-nuclear-review-subagent""]
        AG_SNCQ[""agent: thermo-nuclear-code-quality-review-subagent""]
        SK_TNR[""skill: thermo-nuclear-review""]
        SK_TNCQ[""skill: thermo-nuclear-code-quality-review""]
    end

    REQ --> SK_TH
    SK_TH -- "parallel Task calls" --> AG_SNR
    SK_TH -- "parallel Task calls" --> AG_SNCQ
    AG_SNR -- "loads rubric" --> SK_TNR
    AG_SNCQ -- "loads rubric" --> SK_TNCQ
```
Sources: [thermos/README.md:13-37](), [thermos/agents/thermo-nuclear-review-subagent.md:1-12](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-12]()

---

## Core Subagents and Review Rubrics

### thermo-nuclear-review and Review Subagent
The `thermo-nuclear-review` skill `[thermos/skills/thermo-nuclear-review/SKILL.md:1-51]()` and its corresponding agent `[thermos/agents/thermo-nuclear-review-subagent.md:1-28]()` focus on deep correctness and security. 

* **Scope**: Restricts findings strictly to added or modified code in the diff `[thermos/skills/thermo-nuclear-review/SKILL.md:15-18]()`.
* **Key Guidelines**: Traces cross-package side effects (Breaking Functionality), identifies developer experience regressions like secret handling changes or port remappings (Breaking Devex), and checks for bypassed feature gates (Feature Leaks) `[thermos/skills/thermo-nuclear-review/SKILL.md:20-33]()`.
* **PR Discussion Integration**: Verifies PR/MR comments using `gh` or `glab` CLI to incorporate BugBot or reviewer feedback after performing an independent review `[thermos/skills/thermo-nuclear-review/SKILL.md:43-45]`, `[thermos/agents/thermo-nuclear-review-subagent.md:18-19]()`.

Sources: [thermos/skills/thermo-nuclear-review/SKILL.md:1-51](), [thermos/agents/thermo-nuclear-review-subagent.md:1-28]()

### thermo-nuclear-code-quality-review and Quality Subagent
The `thermo-nuclear-code-quality-review` skill `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103]()` and agent `[thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-23]()` enforce strict maintainability and structural standards.

* **Code Judo**: Seeks structural restructurings that eliminate whole categories of complexity while preserving behavior `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:11,27-32]()`.
* **The 1k-Line Rule**: Treats PRs pushing files past 1,000 lines without structural justification as a code quality smell `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:34-38]()`.
* **Spaghetti Detection**: Flags ad-hoc conditionals, scattered special cases, and boundary leaks as design flaws `[thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:40-44,61-64]()`.

Sources: [thermos/skills/thermo-nuclear-code-quality-review/SKILL.md:1-103](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:1-23]()

---

## Thermos Orchestrator & Execution Data Flow

The orchestrator coordinates context collection and parallel subagent dispatch `[thermos/README.md:56-62]`, `[thermos/agents/thermo-nuclear-review-subagent.md:26-28]()`.

### Execution Flow and Entity Mapping
The following diagram bridges user-initiated orchestration commands to the underlying execution functions and subagent entities.

**Orchestration Execution Bridge**
```mermaid
flowchart TD
    subgraph UserIntent ["User Intent Space"]
        CMD[""Double review (thermos)""]
    end

    subgraph OrchestratorExecution ["Code Entity Space: Orchestration Execution"]
        GATHER[""git diff main...HEAD + file contents""]
        PARALLEL[""Task dispatch (run_in_background: true)""]
        SUB_R[""thermo-nuclear-review-subagent""]
        SUB_Q[""thermo-nuclear-code-quality-review-subagent""]
        SYNTH[""Deduplicate & weight findings""]
    end

    CMD --> GATHER
    GATHER --> PARALLEL
    PARALLEL --> SUB_R
    PARALLEL --> SUB_Q
    SUB_R --> SYNTH
    SUB_Q --> SYNTH
```
Sources: [thermos/README.md:56-60](), [thermos/agents/thermo-nuclear-review-subagent.md:28](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:23]()

### Sequence of Operations
```mermaid
sequenceDiagram
    participant T as ""skill: thermos""
    participant S as ""Shell/Explore""
    participant R as ""thermo-nuclear-review-subagent""
    participant Q as ""thermo-nuclear-code-quality-review-subagent""

    T->>S: ""git diff + cat changed files""
    S-->>T: ""Context (Diff + Contents)""
    Note over T: ""Start Parallel Execution""
    T->>R: ""Run Audit (Security/Correctness)""
    T->>Q: ""Run Audit (Maintainability)""
    R-->>T: ""Prioritized Findings""
    Q-->>T: ""Prioritized Findings""
    T->>T: ""Deduplicate & Weight Findings""
    T-->>User: ""Unified Verdict""
```
Sources: [thermos/README.md:56-60](), [thermos/agents/thermo-nuclear-review-subagent.md:28](), [thermos/agents/thermo-nuclear-code-quality-review-subagent.md:23]()

---

## Migration from Cursor Team Kit

Previously, `thermo-nuclear-code-quality-review` was bundled within `cursor-team-kit` `[thermos/README.md:64-66]()`. As of Thermos v1.0.0, all thermo-nuclear capabilities are consolidated into the standalone Thermos plugin `[thermos/CHANGELOG.md:3-7]()`. 

**Migration steps:**
1. Install the `thermos` plugin using `/add-plugin thermos` `[thermos/README.md:8]()`.
2. Remove deprecated thermo entries from `cursor-team-kit` configurations to avoid duplicate agent responses `[thermos/README.md:66]()`.

Sources: [thermos/README.md:64-67](), [thermos/CHANGELOG.md:1-8](), [thermos/.cursor-plugin/plugin.json:1-32]()

---

