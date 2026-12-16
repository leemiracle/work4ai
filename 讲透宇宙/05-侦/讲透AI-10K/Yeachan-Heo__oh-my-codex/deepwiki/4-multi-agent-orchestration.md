<!-- source: DeepWiki mcp.deepwiki.com · repo Yeachan-Heo/oh-my-codex · page 4 Multi-Agent Orchestration · fetched 2026-11-19 -->

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/skills.html](docs/skills.html)
- [prompts/executor.md](prompts/executor.md)
- [prompts/explore-harness.md](prompts/explore-harness.md)
- [prompts/explore.md](prompts/explore.md)
- [prompts/qa-tester.md](prompts/qa-tester.md)
- [prompts/verifier.md](prompts/verifier.md)
- [src/catalog/__tests__/generator.test.ts](src/catalog/__tests__/generator.test.ts)
- [src/catalog/__tests__/schema.test.ts](src/catalog/__tests__/schema.test.ts)
- [src/catalog/generated/public-catalog.json](src/catalog/generated/public-catalog.json)
- [src/catalog/manifest.json](src/catalog/manifest.json)
- [src/catalog/schema.ts](src/catalog/schema.ts)
- [src/cli/__tests__/setup-skills-overwrite.test.ts](src/cli/__tests__/setup-skills-overwrite.test.ts)
- [src/hooks/__tests__/prompt-guidance-contract.test.ts](src/hooks/__tests__/prompt-guidance-contract.test.ts)
- [src/hooks/keyword-registry.ts](src/hooks/keyword-registry.ts)
- [templates/AGENTS.md](templates/AGENTS.md)
- [templates/catalog-manifest.json](templates/catalog-manifest.json)

</details>



## Purpose and Scope

This page provides a high-level overview of the multi-agent orchestration subsystem in oh-my-codex (OMX). The orchestration layer coordinates specialized agent roles, workflow skills, execution pipelines, and planning gates atop Codex CLI. 

For full technical details, consult the child pages:
- [AGENTS.md Schema](#4.1) — Operating contract structure, XML sections, and authority model
- [Agent Catalog and Prompts](#4.2) — Role definitions in `prompts/` and posture-aware routing
- [Skills System](#4.3) — `skills/` directory structure, `SKILL.md` format, and lifecycle
- [Child Agent Protocol](#4.4) — Delegation rules, subagent tracking, and leader contracts
- [Keyword Detection and Skill Activation](#4.5) — Explicit/implicit triggers and triage heuristics
- [Pipeline Orchestration](#4.6) — Autopilot pipeline orchestrator and stage execution
- [Ralplan-First Gate](#4.7) — Underspecification detection and ralplan runtime/advisory mode
- [Workflow Modes: Ralph, Ultragoal, and Goal Workflows](#4.8) — Tracked workflow states and goal artifacts

---

## AGENTS.md Operating Contract

The `AGENTS.md` file defines the primary operating contract for all agents in the workspace, establishing authority boundaries, delegation rules, and runtime guarantees `[templates/AGENTS.md:10-13]()`. It uses structured XML tags and marker-bounded runtime overlays to enforce workspace policies without overwriting custom edits `[templates/AGENTS.md:15-20]()`.

For details on schema structure and parser rules, see [AGENTS.md Schema](#4.1).

Title: Natural Language Space to Code Entity Space: AGENTS.md Contract Routing
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserInstruction["User Instruction"]
        OperatingDirective["Autonomy Directive & Operating Principles"]
    end

    subgraph "Code_Entity_Space"
        AgentsContract["templates/AGENTS.md"]
        PromptTemplates["prompts/*.md"]
    end

    UserInstruction --> AgentsContract
    OperatingDirective --> AgentsContract
    AgentsContract -->|"governs"| PromptTemplates
```
Sources: [templates/AGENTS.md:1-14]()

---

## Agent Catalog and Prompts

Role prompts under `prompts/*.md` define narrow execution surfaces for specialized tasks `[templates/AGENTS.md:12]`. These roles operate subordinate to the top-level `AGENTS.md` contract `[templates/AGENTS.md:12-13]()`. The catalog records metadata for active roles such as `planner`, `architect`, `critic`, and `executor` `[src/catalog/manifest.json:206-276]()`.

For role definitions, prompt contracts, and native configurations, see [Agent Catalog and Prompts](#4.2).

---

## Skills System and Keyword Activation

Workflow skills located in `skills/` provide repeatable execution modes driven by `SKILL.md` configurations `[src/catalog/manifest.json:4-204]()`. The system parses user prompts for explicit tokens (e.g., `$ralplan`) and implicit phrases using regex matchers and priority sorting `[src/hooks/keyword-registry.ts:8-115]()`.

Title: Natural Language Space to Code Entity Space: Skill Keyword Dispatch
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt Text (e.g., '$ralplan')"]
        IntentMatch["Intent & Trigger Detection"]
    end

    subgraph "Code_Entity_Space"
        KeywordRegistry["src/hooks/keyword-registry.ts"]
        CatalogManifest["src/catalog/manifest.json"]
        SkillDir["skills/ralplan/SKILL.md"]
    end

    UserPrompt --> IntentMatch
    IntentMatch --> KeywordRegistry
    KeywordRegistry -->|"resolves token"| CatalogManifest
    CatalogManifest -->|"loads"| SkillDir
```
Sources: [src/hooks/keyword-registry.ts:8-115](), [src/catalog/manifest.json:74-80]()

For directory structure, SKILL.md rules, and sunset stubs, see [Skills System](#4.3). For triage heuristics and intent validation, see [Keyword Detection and Skill Activation](#4.5).

---

## Coordination Mechanisms and Delegation

Agents delegate subtasks under bounded execution rules defined in the coordination layer `[templates/AGENTS.md:56-70]()`. Leaders manage mode selection, state progression, and final verification, while native subagents or team workers handle parallelized implementation lanes `[templates/AGENTS.md:28-29]()`.

- **Child Agent Protocol**: Governs worker concurrency, subagent tracking, and bounded execution scopes. For details, see [Child Agent Protocol](#4.4).
- **Ralplan-First Gate**: Intercepts underspecified prompts and redirects vague tasks into deep-interview and consensus planning stages `[skills/ralplan/SKILL.md:37-78]()`. For details, see [Ralplan-First Gate](#4.7).
- **Pipeline Orchestration**: Manages sequential multi-stage execution flows and artifact passing. For details, see [Pipeline Orchestration](#4.6).
- **Workflow Modes**: Tracks state machine transitions across execution modes like Ralph, Ultragoal, and goal workflows `[src/catalog/manifest.json:13-74]()`. For details, see [Workflow Modes: Ralph, Ultragoal, and Goal Workflows](#4.8).

Sources: [templates/AGENTS.md:56-70](), [skills/ralplan/SKILL.md:37-78](), [src/catalog/manifest.json:13-74]()

---

