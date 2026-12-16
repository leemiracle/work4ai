<!-- source: DeepWiki mcp.deepwiki.com · repo cursor/plugins · page 3 Official Plugins · fetched 2026-11-19 -->

# Official Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor-plugin/marketplace.json](.cursor-plugin/marketplace.json)
- [README.md](README.md)
- [third_party/tailscale/.cursor-plugin/plugin.json](third_party/tailscale/.cursor-plugin/plugin.json)
- [third_party/tailscale/CHANGELOG.md](third_party/tailscale/CHANGELOG.md)
- [third_party/tailscale/LICENSE](third_party/tailscale/LICENSE)
- [third_party/tailscale/README.md](third_party/tailscale/README.md)
- [third_party/tailscale/assets/logo.svg](third_party/tailscale/assets/logo.svg)
- [third_party/tailscale/skills/tailscale-setup/SKILL.md](third_party/tailscale/skills/tailscale-setup/SKILL.md)

</details>





## Purpose and Scope

This document provides a high-level catalog of all official plugins available in the Cursor plugin marketplace. The marketplace indexes core developer tools, custom agent frameworks, utility renderers, voice capabilities, and third-party integrations `[.cursor-plugin/marketplace.json:1-213]()`. Each official plugin exists as a standalone directory at the repository root `[README.md:3-65]()`.

As a PARENT page, this catalog maintains a high-level overview. For deep technical details, refer to the child pages linked in each section.

Sources: `[.cursor-plugin/marketplace.json:1-213]`, `[README.md:3-65]()`

## Plugin Categories

The marketplace organizes official plugins into functional categories based on their role in the Cursor ecosystem:

| Category | Purpose | Plugin Examples |
|----------|---------|-----------------|
| **Developer Workflow** | CI automation, code review, quality audits, and team toolkits | `cursor-team-kit`, `thermos`, `agent-compatibility`, `dyl-stack` |
| **Agentic Orchestration** | Parallel execution, autonomous loops, and incremental memory | `orchestrate`, `ralph-loop`, `continual-learning` |
| **Canvas and Utility** | UI rendering, CLI design patterns, and learning path mapping | `pr-review-canvas`, `docs-canvas`, `teaching`, `cli-for-agent` |
| **High-Rigor Systems** | Advanced agentic frameworks with principle-driven architectures | `pstack` |
| **Voice and Model Consultation** | Multimodal xAI voice integration and second-opinion reasoning advisors | `grok-voice`, `advisor` |

Sources: `[.cursor-plugin/marketplace.json:10-213]`, `[README.md:7-108]()`

## Marketplace Registry Structure

The central registry at `.cursor-plugin/marketplace.json` defines the official plugin index using a `plugins` array that maps marketplace identifiers to local source directories `[.cursor-plugin/marketplace.json:1-213]()`.

Diagram: Marketplace Registry Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        REGISTRY["MarketplaceRegistryManifest"]
        PLUGIN_DEF["PluginDefinitionEntry"]
    end

    subgraph "CodeEntitySpace"
        JSON_MANIFEST[".cursor-plugin/marketplace.json"]
        DIR_TEAM["cursor-team-kit/"]
        DIR_ORCH["orchestrate/"]
        DIR_PSTACK["pstack/"]
        DIR_VOICE["grok-voice/"]
    end

    REGISTRY --> JSON_MANIFEST
    PLUGIN_DEF --> DIR_TEAM
    PLUGIN_DEF --> DIR_ORCH
    PLUGIN_DEF --> DIR_PSTACK
    PLUGIN_DEF --> DIR_VOICE

    JSON_MANIFEST -.->|"indexes"| PLUGIN_DEF
```
Sources: `[.cursor-plugin/marketplace.json:1-213]`, `[README.md:3-65]()`

## 3.1 Developer Workflow Plugins

Developer workflow plugins enhance day-to-day engineering through automated CI watchers, strict branch reviews, compiler checks, and codebase compatibility scans.

*   **Cursor Team Kit Plugin**: Internal workflows for local automation, `ci-watcher` agent, CI/CD verification (`loop-on-ci`, `fix-ci`), code cleanup (`deslop`, `check-compiler-errors`), control surfaces (`control-cli`, `control-ui`), and review-and-ship assets `[cursor-team-kit/.cursor-plugin/plugin.json:1-33]`, `[cursor-team-kit/README.md:1-52]()`.
*   **Thermos Plugin**: Thermo-nuclear branch review with deep correctness/security audits, code-judo, 1k-line rules, spaghetti detection, and parallel subagents `[.cursor-plugin/marketplace.json:27-30]()`.
*   **Agent Compatibility Plugin**: CLI-backed repository scans and agents auditing startup, validation, and docs against reality using a blended scoring model `[.cursor-plugin/marketplace.json:42-45]()`.
*   **Dyl Stack Plugin**: Personal agent style layered on `pstack`, featuring `dyl-mode`, `dyl-review`, `dyl-ready-pr`, `build-figma`, and the `dyl-agent` subagent `[.cursor-plugin/marketplace.json:22-25]()`.

For details, see [Developer Workflow Plugins](#3.1).

Sources: `[cursor-team-kit/.cursor-plugin/plugin.json:1-33]`, `[cursor-team-kit/README.md:1-53]`, `[.cursor-plugin/marketplace.json:22-30, 42-45]()`

## 3.2 Agentic Orchestration Plugins

These plugins enable large-scale parallel agent execution, self-referential AI loops, and incremental context updates.

*   **Orchestrate Plugin**: Planner/Worker/Verifier/Subplanner node hierarchy, CLI (`kickoff`, `run`, `spawn`), `AgentManager` state machine, and `plan.json`/`state.json` lifecycle `[.cursor-plugin/marketplace.json:67-71]()`.
*   **Ralph Loop Plugin**: Iterative self-referential AI loops using the Ralph Wiggum technique, stop-hook mechanisms, and completion promises `[.cursor-plugin/marketplace.json:37-40]()`.
*   **Continual Learning Plugin**: Incremental transcript-driven memory updates for `AGENTS.md` via `agents-memory-updater` subagent and stop-hook cadence logic `[continual-learning/.cursor-plugin/plugin.json:1-29]()`.

For details, see [Agentic Orchestration Plugins](#3.2).

Sources: `[.cursor-plugin/marketplace.json:17-20, 37-40, 67-71]`, `[continual-learning/.cursor-plugin/plugin.json:1-29]()`

## 3.3 Canvas and Utility Plugins

Canvas and utility plugins render complex structures as interactive boards and establish robust patterns for agent-accessible CLIs and learning paths.

*   **Canvas Plugins**: `pr-review-canvas` (grouping diffs by reviewer value: core logic, wiring, boilerplate; inline callouts for risky hunks) and `docs-canvas` (overview card, table of contents, mixed prose/code/diagram sections) `[.cursor-plugin/marketplace.json:52-60]()`.
*   **CLI for Agents and Teaching Plugins**: Standardized patterns for agent-friendly CLIs (`cli-for-agent`: non-interactive flags, structured errors, dry-run) and skill-mapping/learning paths (`teaching`: `create-learning-path`, `run-learning-retrospective`) `[.cursor-plugin/marketplace.json:11-15, 47-50]()`.

For details, see [Canvas and Utility Plugins](#3.3).

Sources: `[.cursor-plugin/marketplace.json:11-15, 47-60]()`

## 3.4 pstack Plugin

A high-rigor agentic workflow system designed by Lauren Tan that emphasizes deep architectural planning over superficial edits `[pstack/.cursor-plugin/plugin.json:1-31]`, `[pstack/README.md:1-13]()`. Features include `poteto-mode` as primary orchestrator `[pstack/skills/poteto-mode/SKILL.md:1-9]`, 23 execution playbooks `[pstack/README.md:38-79]`, 21-rule principles index, setup automation via `/setup-pstack` `[pstack/skills/setup-pstack/SKILL.md:1-8]`, core reasoning skills (`architect` `[pstack/skills/architect/SKILL.md:1-10]`, `how` `[pstack/skills/how/SKILL.md:1-5]`, `why` `[pstack/skills/why/SKILL.md:1-5]`, `arena` `[pstack/skills/arena/SKILL.md:1-5]`, `interrogate` `[pstack/skills/interrogate/SKILL.md:1-5]`, `reflect` `[pstack/skills/reflect/SKILL.md:1-5]`), and the `benny` automation system.

Diagram: Pstack Framework Structure
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PSTACK_FRAMEWORK["PstackWorkflowFramework"]
        POTETO_MODE["PotetoModeOrchestrator"]
    end

    subgraph "CodeEntitySpace"
        DIR_PSTACK["pstack/"]
        SKILL_SETUP["setup-pstack"]
        SKILL_ARCH["architect"]
        SKILL_ARENA["arena"]
        SKILL_REFLECT["reflect"]
        RULES_MODEL["pstack-models.mdc"]
    end

    PSTACK_FRAMEWORK --> DIR_PSTACK
    DIR_PSTACK --> POTETO_MODE
    POTETO_MODE --> SKILL_SETUP
    POTETO_MODE --> SKILL_ARCH
    POTETO_MODE --> SKILL_ARENA
    POTETO_MODE --> SKILL_REFLECT
    SKILL_SETUP --> RULES_MODEL
```
Sources: `[pstack/.cursor-plugin/plugin.json:1-31]`, `[pstack/README.md:1-79]`, `[pstack/skills/poteto-mode/SKILL.md:1-9]`, `[pstack/skills/setup-pstack/SKILL.md:1-8]`, `[pstack/skills/architect/SKILL.md:1-10]`, `[pstack/skills/how/SKILL.md:1-5]`, `[pstack/skills/why/SKILL.md:1-5]`, `[pstack/skills/arena/SKILL.md:1-5]`, `[pstack/skills/interrogate/SKILL.md:1-5]`, `[pstack/skills/reflect/SKILL.md:1-5]()`

For details, see [pstack Plugin](#3.4).

## 3.5 Voice and Model-Consultation Plugins

Voice and model-consultation plugins extend agent capabilities with real-time audio modalities via xAI APIs and structured second-opinion reasoning checkpoints.

*   **Grok Voice Plugin**: Real-time speech-to-speech (`wss://api.x.ai/v1/realtime`), dictation, read-aloud TTS, and fix loops `[grok-voice/.cursor-plugin/plugin.json:1-33]()`.
*   **Advisor Plugin**: Consults a stronger model at decision checkpoints, using `.cursor/advisor/state.json`, checkpoint protocol, briefing templates, and wrapper hooks `[.cursor-plugin/marketplace.json:77-85]()`.

For details, see [Voice and Model-Consultation Plugins](#3.5).

Sources: `[grok-voice/.cursor-plugin/plugin.json:1-33]`, `[.cursor-plugin/marketplace.json:77-85]()`

---

