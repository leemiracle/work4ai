<!-- source: DeepWiki mcp.deepwiki.com · repo mattpocock/skills · page 8 Experimental, Misc and Deprecated Skills · fetched 2026-12-01 -->

# Experimental, Procedures, and Deprecated Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [README.md](README.md)
- [skills/deprecated/README.md](skills/deprecated/README.md)
- [skills/engineering/README.md](skills/engineering/README.md)
- [skills/in-progress/README.md](skills/in-progress/README.md)
- [skills/misc/README.md](skills/misc/README.md)

</details>



This page provides an overview of non-promoted skills located in `skills/in-progress/`, `skills/misc/`, and `skills/deprecated/` [skills/in-progress/README.md:1-3](), [skills/misc/README.md:1-3](), [skills/deprecated/README.md:1-3](). It explains the graduation lifecycle of skills moving from experimental betas to stable core categories, one-off utility buckets, and the retirement policy for deprecated capabilities.

## Skill Lifecycle and Graduation

Skills in this repository follow a structured progression based on stability and maturity:
1. **In-Progress**: Experimental betas located in `skills/in-progress/` [skills/in-progress/README.md:1-3](). These are public for feedback, excluded from `.claude-plugin/plugin.json` and top-level documentation, and require individual installation [skills/in-progress/README.md:3-9]().
2. **Stable (Promoted)**: Core engineering and productivity skills included in the plugin manifest [.claude-plugin/plugin.json:21-49]().
3. **Misc**: One-off utilities and guardrails kept around but not promoted in the default plugin distribution [skills/misc/README.md:1-3]().
4. **Deprecated**: Retired skills. The `skills/deprecated/` bucket is kept clean via a delete-rather-than-archive policy [skills/deprecated/README.md:1-3]().

**Skill Graduation Flow**
```mermaid
graph TD
    subgraph "InProgressSpace"
        A["skills/in-progress/README.md"] --> B["IndividualInstallation"]
    end
    subgraph "CoreSpace"
        B --> C[".claude-plugin/plugin.json"]
    end
    subgraph "RetirementSpace"
        C --> D["skills/deprecated/README.md"]
        D --> E["DeleteRatherThanArchive"]
    end
```
Sources:
- [skills/in-progress/README.md:1-9]()
- [.claude-plugin/plugin.json:21-49]()
- [skills/misc/README.md:1-3]()
- [skills/deprecated/README.md:1-3]()

## In-Progress Skills

Experimental skills in `skills/in-progress/` are public betas that can change or disappear without warning [skills/in-progress/README.md:1-3](). They must be installed individually using `npx skills@latest add mattpocock/skills --skill=<name>` [skills/in-progress/README.md:5-9]().

### 8.1 In-Progress Writing Skills

The writing betas (`writing-fragments`, `writing-beats`, and `writing-shape`) provide a structured pipeline for article creation, from mining raw nuggets in grilling sessions to choose-your-own-adventure beat assembly and paragraph-by-paragraph refinement [skills/in-progress/README.md:12-14]().

For details, see [In-Progress Writing Skills](#8.1).

### 8.2 In-Progress Workflow Skills

Workflow betas like `loop-me` and `claude-handoff` manage stateful workflow execution, checkpoints, and background session handoffs using `claude --bg` [skills/in-progress/README.md:11-15]().

For details, see [In-Progress Workflow Skills](#8.2).

### 8.3 Setup-TS-Deep-Modules

The `setup-ts-deep-modules` skill configures `dependency-cruiser` in TypeScript codebases to enforce deep module boundaries where internal implementation is hidden behind strict entry points [skills/in-progress/README.md:16-16]().

For details, see [Setup-TS-Deep-Modules](#8.3).

### 8.4 Software Factory Vocabulary

The in-progress `software-factory` skill provides a shared vocabulary for designing autonomous agent systems (tasks, triggers, runs, runners) and the service slots it integrates with [skills/in-progress/README.md:17-17]().

For details, see [Software Factory Vocabulary](#8.4).

**In-Progress Skills Architecture**
```mermaid
graph TD
    subgraph "InProgressEntitySpace"
        W1["skills/in-progress/writing-fragments/SKILL.md"]
        W2["skills/in-progress/writing-beats/SKILL.md"]
        W3["skills/in-progress/writing-shape/SKILL.md"]
        L["skills/in-progress/loop-me/SKILL.md"]
        H["skills/in-progress/claude-handoff/SKILL.md"]
        D["skills/in-progress/setup-ts-deep-modules/SKILL.md"]
        S["skills/in-progress/software-factory/SKILL.md"]
    end
    subgraph "Capabilities"
        C1["RawNuggetMining"]
        C2["BeatAssembly"]
        C3["ParagraphRefinement"]
        C4["StatefulWorkflows"]
        C5["BackgroundHandoff"]
        C6["DependencyCruiserEnforcement"]
        C7["SoftwareFactoryVocabulary"]
    end
    W1 --> C1
    W2 --> C2
    W3 --> C3
    L --> C4
    H --> C5
    D --> C6
    S --> C7
```
Sources:
- [skills/in-progress/README.md:11-17]()

## Misc and Deprecated Buckets

### 8.5 Misc and Deprecated Buckets

The `skills/misc/` bucket contains auxiliary utilities such as `git-guardrails-claude-code`, `migrate-to-shoehorn`, `scaffold-exercises`, and `setup-pre-commit` [skills/misc/README.md:5-8](). The `skills/deprecated/` bucket enforces a clean codebase by deleting retired skills rather than archiving them [skills/deprecated/README.md:1-3]().

For details, see [Misc and Deprecated Buckets](#8.5).

**Misc Utilities and Deprecation Workflow**
```mermaid
graph TD
    subgraph "MiscEntitySpace"
        G["skills/misc/git-guardrails-claude-code/SKILL.md"]
        M["skills/misc/migrate-to-shoehorn/SKILL.md"]
        E["skills/misc/scaffold-exercises/SKILL.md"]
        P["skills/misc/setup-pre-commit/SKILL.md"]
    end
    subgraph "Functions"
        F1["BlockDangerousGitCommands"]
        F2["MigrateTypeAssertions"]
        F3["GenerateExerciseStructures"]
        F4["ConfigurePreCommitHooks"]
    end
    subgraph "DeprecationPolicy"
        R["skills/deprecated/README.md"]
        Del["DeleteRatherThanArchive"]
    end
    G --> F1
    M --> F2
    E --> F3
    P --> F4
    R --> Del
```
Sources:
- [skills/misc/README.md:5-8]()
- [skills/deprecated/README.md:1-3]()

---

