<!-- source: DeepWiki mcp.deepwiki.com · repo JuliusBrussee/caveman · page 2 Skill Definition & Behavior · fetched 2026-11-19 -->

# Skill Definition & Behavior

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/agent-skills.generated.ts](packages/cli/src/agent-skills.generated.ts)
- [plugins/caveman/skills/caveman/SKILL.md](plugins/caveman/skills/caveman/SKILL.md)
- [plugins/caveman/skills/megacave/SKILL.md](plugins/caveman/skills/megacave/SKILL.md)
- [plugins/caveman/skills/ultracave/SKILL.md](plugins/caveman/skills/ultracave/SKILL.md)
- [skills/activation-rule.mjs](skills/activation-rule.mjs)
- [skills/caveman-help/SKILL.md](skills/caveman-help/SKILL.md)
- [skills/caveman-learn/SKILL.md](skills/caveman-learn/SKILL.md)
- [skills/caveman-learn/tests/skill-file.test.mjs](skills/caveman-learn/tests/skill-file.test.mjs)
- [skills/caveman/SKILL.md](skills/caveman/SKILL.md)
- [skills/megacave/SKILL.md](skills/megacave/SKILL.md)
- [skills/ultracave/SKILL.md](skills/ultracave/SKILL.md)
- [src/rules/caveman-activate.md](src/rules/caveman-activate.md)
- [src/tools/caveman-init.js](src/tools/caveman-init.js)
- [tests/test_caveman_init.js](tests/test_caveman_init.js)

</details>



This page defines the core logic, linguistic constraints, and operational modes of the `caveman` skill. The behavior is governed by a central specification (`SKILL.md`) that instructs the AI agent to prioritize token efficiency without sacrificing technical precision [skills/caveman/SKILL.md:4-5]().

## Core Specification & Architecture

The `caveman` skill is driven by the primary specification in `skills/caveman/SKILL.md`, which serves as the system prompt for prompt-level compression [skills/caveman/SKILL.md:1-9](). The compiler pipeline (`skills/compile.mjs` and `packages/cli/src/agent-skills.generated.ts`) compiles these skill specifications into embedded bundles and IDE rule generators like `src/tools/caveman-init.js` [packages/cli/src/agent-skills.generated.ts:1-12](), [src/tools/caveman-init.js:16-18]().

### Operational Logic Flow

The following diagram illustrates how the `caveman` skill processes a user request from natural language space to code execution space, utilizing rules compiled from `skills/caveman/SKILL.md` and executed via `src/tools/caveman-init.js`.

**Logic Flow: Natural Language to Code Entity Space**
```mermaid
graph TD
    UserPrompt["UserPrompt"] --> TriggerCheck{"TriggerDetected"}
    TriggerCheck -- "Yes (/caveman)" --> LoadSkill["loadSkill(skills/caveman/SKILL.md)"]
    TriggerCheck -- "No" --> NormalMode["NormalResponse"]
    
    LoadSkill --> IntensityCheck{"CheckIntensity"}
    IntensityCheck -- "caveman" --> ApplyFull["ApplyFullRules"]
    IntensityCheck -- "ultracave" --> ApplyUltra["ApplyUltraRules"]
    IntensityCheck -- "megacave" --> ApplyWenyan["ApplyWenyanRules"]
    
    ApplyFull --> SafetyCheck{"AutoClarityOverride"}
    ApplyUltra --> SafetyCheck
    ApplyWenyan --> SafetyCheck
    
    SafetyCheck -- "Yes (Security/Destructive)" --> NormalClarification["NormalLanguageWarning"]
    SafetyCheck -- "No" --> FinalOutput["CompressedTechnicalResponse"]
    
    NormalClarification --> FinalOutput
```
Sources: [skills/caveman/SKILL.md:1-9](), [src/tools/caveman-init.js:16-39](), [packages/cli/src/agent-skills.generated.ts:11-15]()

---

## Modes & Intensity Levels

Caveman supports multiple distinct tiers of compression to balance readability with token savings. The default mode is `caveman` [skills/caveman-help/SKILL.md:16]().

- **caveman**: The standard voice. Answer first, fluff gone, every technical fact kept [skills/caveman/SKILL.md:4-6]().
- **ultracave**: Maximum compression using fragments, stripping grammar and conjunctions where order remains clear [plugins/caveman/skills/ultracave/SKILL.md:4-6]().
- **megacave (wenyan)**: Classical Chinese (`文言文`) register utilizing specialized particles and characters for extreme character-level reduction while keeping technical identifiers verbatim [skills/megacave/SKILL.md:4-6]().

For detailed transformation examples, legacy mode mappings, and grammar rules for each tier, see [Modes & Intensity Levels](#2.1).

Sources: [skills/caveman/SKILL.md:1-7](), [plugins/caveman/skills/ultracave/SKILL.md:1-8](), [skills/megacave/SKILL.md:1-8](), [skills/caveman-help/SKILL.md:14-19]()

---

## Linguistic Rules & Boundaries

The skill follows a strict protocol to ensure that while prose is minimized, technical utility and correctness are preserved [skills/caveman/SKILL.md:11-14]().

- **Stripped**: Articles (`a`, `an`, `the`), conversational fillers, pleasantries, hedging, and repetitive summaries [skills/caveman/SKILL.md:37-40]().
- **Preserved (Payload)**: Code blocks, CLI commands, file paths, numbers, units, API names, error strings, and negations (`not`, `never`, `no`, `only`) [skills/caveman/SKILL.md:47-58]().
- **Auto-Clarity Override**: Automatically temporarily reverts to normal prose for security warnings, irreversible actions, ambiguous step orders, or user confusion [skills/caveman/SKILL.md:72-83]().

For the full breakdown of linguistic rules and protected boundaries, see [Linguistic Rules & Boundaries](#2.2).

Sources: [skills/caveman/SKILL.md:21-60](), [skills/caveman/SKILL.md:72-83]()

---

## Trigger & Command Reference

Activation occurs via slash commands (`/caveman`, `/ultracave`, `/megacave`), natural language intent cues ("talk like caveman", "less tokens"), or automated rule injection via `src/tools/caveman-init.js` [skills/caveman/SKILL.md:5-6](), [src/tools/caveman-init.js:2-6](), [skills/caveman-help/SKILL.md:16-18]().

**Code Entity Space: Hook & State Integration**
```mermaid
graph LR
    subgraph "User Commands"
        Cmd["SlashCommand /caveman"]
        InitScript["src/tools/caveman-init.js"]
    end

    subgraph "Execution Layer"
        RuleBody["RULE_BODY injection"]
        Tracker["caveman-mode-tracker.js"]
        SkillFile["skills/caveman/SKILL.md"]
    end

    subgraph "Agent Integration"
        CursorRules[".cursor/rules/caveman.mdc"]
        WindsurfRules[".windsurf/rules/caveman.md"]
        AgentsMD["AGENTS.md"]
    end

    Cmd --> Tracker
    InitScript --> RuleBody
    RuleBody --> CursorRules
    RuleBody --> WindsurfRules
    RuleBody --> AgentsMD
    Tracker --> SkillFile
```
Sources: [skills/caveman/SKILL.md:5-7](), [src/tools/caveman-init.js:16-39](), [src/tools/caveman-init.js:101-125]()

For a complete reference on activation triggers, slash commands, deactivation sequences, and IDE integration files, see [Trigger & Command Reference](#2.3).

Sources: [skills/caveman/SKILL.md:5-18](), [src/tools/caveman-init.js:1-125](), [skills/caveman-help/SKILL.md:1-35]()

---

## Companion Skills Catalog

Beyond core compression (`caveman`, `ultracave`, `megacave`), the `skills/` tree contains specialized assistant skills such as `caveman-help`, `caveman-learn`, `caveman-commit`, `caveman-review`, and `caveman-compress` [skills/caveman-help/SKILL.md:25-30](), [skills/caveman-learn/SKILL.md:1-5](). These modular skills handle tasks ranging from token sink analysis and consent-gated refactoring to diff summarization and memory offloading [skills/caveman-learn/SKILL.md:6-45]().

For a full tour of the companion skills catalog and workflow integrations, see [Companion Skills Catalog](#2.4).

Sources: [skills/caveman-help/SKILL.md:23-31](), [skills/caveman-learn/SKILL.md:1-10]()

---

